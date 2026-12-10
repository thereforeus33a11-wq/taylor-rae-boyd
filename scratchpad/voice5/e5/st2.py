"""E5: StyleTTS2 (yl4579/StyleTTS2, MIT code; LibriTTS checkpoint from HF yl4579/StyleTTS2-LibriTTS) on CPU, fed
IPA phonemes directly (its own phonemizer is bypassed), with the style taken ONLY from b22's designed audio.
Import as a module: m = ST2(); s = m.style(['ref.wav', ...]); wav, info = m.say(ipa, s, alpha=..., ...).
The inference math is the repo's Demo/Inference_LibriTTS.ipynb `inference()`, unchanged except:
  - phonemes come in as an IPA string (the phone's own phonemizer path, see phon.mjs), tokenized the way the
    training lists are written: words and punctuation separated by single spaces;
  - optional per-token duration scale (dur_scale: list of floats or None) applied before rounding;
  - a seed per call, and the predicted per-token durations are returned for alignment checks."""
import os, sys, re, time
E = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(E, 'dl', 'repo', 'StyleTTS2')
CKPT = os.path.join(E, 'dl', 'hf', 'Models', 'LibriTTS')
sys.path.insert(0, REPO)
import numpy as np, torch, yaml, librosa, torchaudio
from munch import Munch

torch.set_num_threads(int(os.environ.get('THREADS', '4')))
from models import build_model, ASRCNN, JDCNet                           # noqa: E402  (repo code)
from Utils.PLBERT.util import load_plbert                                # noqa: E402
from Modules.diffusion.sampler import DiffusionSampler, ADPM2Sampler, KarrasSchedule  # noqa: E402

_pad = "$"
_punctuation = ';:,.!?¡¿—…"«»“” '
_letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
_letters_ipa = "ɑɐɒæɓʙβɔɕçɗɖðʤəɘɚɛɜɝɞɟʄɡɠɢʛɦɧħɥʜɨɪʝɭɬɫɮʟɱɯɰŋɳɲɴøɵɸθœɶʘɹɺɾɻʀʁɽʂʃʈʧʉʊʋⱱʌɣɤʍχʎʏʑʐʒʔʡʕʢǀǁǂǃˈˌːˑʼʴʰʱʲʷˠˤ˞↓↑→↗↘'̩'ᵻ"
SYMBOLS = [_pad] + list(_punctuation) + list(_letters) + list(_letters_ipa)
VOCAB = {s: i for i, s in enumerate(SYMBOLS)}                            # = text_utils.TextCleaner's table
PUNCT = '.,!?;:—…"“”'
SR = 24000


def recursive_munch(d):
    if isinstance(d, dict): return Munch((k, recursive_munch(v)) for k, v in d.items())
    if isinstance(d, list): return [recursive_munch(v) for v in d]
    return d


def tokenize(ipa):
    """'hˈeɪə. jˈɛə, ðæts' -> 'hˈeɪə . jˈɛə , ðæts' (training-list format: nltk word_tokenize + ' '.join)."""
    s = re.sub('([' + re.escape(PUNCT) + '])', r' \1 ', ipa)
    return re.sub(r'\s+', ' ', s).strip()


class ST2:
    def __init__(self):
        t0 = time.time()
        cfg = yaml.safe_load(open(os.path.join(CKPT, 'config.yml')))
        j = lambda p: os.path.join(REPO, p)
        # The ASR aligner and the F0 extractor are training-only (dropped below). They are built with random
        # weights, so their checkpoints (which need unsafe unpickling) are never loaded.
        text_aligner = ASRCNN(**yaml.safe_load(open(j(cfg['ASR_config'])))['model_params'])
        pitch_extractor = JDCNet(num_class=1, seq_len=192)
        plbert = load_plbert(j(cfg['PLBERT_dir']).rstrip('/'))
        self.mp = recursive_munch(cfg['model_params'])
        model = build_model(self.mp, text_aligner, pitch_extractor, plbert)
        for k in ('mpd', 'msd', 'wd', 'text_aligner', 'pitch_extractor'):   # training-only parts
            model.pop(k, None)
        params = torch.load(os.path.join(CKPT, 'epochs_2nd_00020.pth'), map_location='cpu', weights_only=True)['net']
        for key in model:
            sd = params[key]
            if all(k.startswith('module.') for k in sd):
                sd = {k[7:]: v for k, v in sd.items()}
            missing, unexpected = model[key].load_state_dict(sd, strict=False)
            if missing or unexpected:
                print(f'[load] {key}: missing {len(missing)} unexpected {len(unexpected)}', missing[:3], unexpected[:3])
        for k in model: model[k].eval()
        self.m = model
        self.sampler = DiffusionSampler(model.diffusion.diffusion, sampler=ADPM2Sampler(),
                                        sigma_schedule=KarrasSchedule(sigma_min=0.0001, sigma_max=3.0, rho=9.0),
                                        clamp=False)
        self.to_mel = torchaudio.transforms.MelSpectrogram(n_mels=80, n_fft=2048, win_length=1200, hop_length=300)
        print(f'[st2] loaded in {time.time() - t0:.1f}s', flush=True)

    def _mel(self, wave):
        mel = self.to_mel(torch.from_numpy(wave).float())
        return (torch.log(1e-5 + mel.unsqueeze(0)) - (-4)) / 4

    @torch.no_grad()
    def style(self, paths):
        """The repo's compute_style() on each file (24 kHz, trimmed at 30 dB), averaged over the files."""
        outs = []
        for p in paths:
            wave, _ = librosa.load(p, sr=SR)
            audio, _ = librosa.effects.trim(wave, top_db=30)
            mel = self._mel(audio)
            outs.append(torch.cat([self.m.style_encoder(mel.unsqueeze(1)), self.m.predictor_encoder(mel.unsqueeze(1))], 1))
        return torch.stack(outs).mean(0)

    def ids(self, ipa):
        tok = tokenize(ipa)
        bad = sorted({c for c in tok if c not in VOCAB})
        return [0] + [VOCAB[c] for c in tok if c in VOCAB], tok, bad

    @torch.no_grad()
    def say(self, ipa, ref_s, alpha=0.3, beta=0.7, diffusion_steps=5, embedding_scale=1.0, seed=0, dur_scale=None,
            speed=1.0):
        m = self.m
        ids, tok, bad = self.ids(ipa)
        torch.manual_seed(seed)
        tokens = torch.LongTensor(ids).unsqueeze(0)
        input_lengths = torch.LongTensor([tokens.shape[-1]])
        text_mask = torch.gt(torch.arange(input_lengths.max()).unsqueeze(0) + 1, input_lengths.unsqueeze(1))
        t_en = m.text_encoder(tokens, input_lengths, text_mask)
        bert_dur = m.bert(tokens, attention_mask=(~text_mask).int())
        d_en = m.bert_encoder(bert_dur).transpose(-1, -2)
        s_pred = self.sampler(noise=torch.randn((1, 256)).unsqueeze(1), embedding=bert_dur,
                              embedding_scale=embedding_scale, features=ref_s, num_steps=diffusion_steps).squeeze(1)
        s, ref = s_pred[:, 128:], s_pred[:, :128]
        ref = alpha * ref + (1 - alpha) * ref_s[:, :128]
        s = beta * s + (1 - beta) * ref_s[:, 128:]
        d = m.predictor.text_encoder(d_en, s, input_lengths, text_mask)
        x, _ = m.predictor.lstm(d)
        duration = torch.sigmoid(m.predictor.duration_proj(x)).sum(axis=-1).squeeze(0) / speed
        if dur_scale is not None:
            duration = duration * torch.tensor([1.0] + list(dur_scale), dtype=duration.dtype)
        pred_dur = torch.round(duration).clamp(min=1)
        n_fr = int(pred_dur.sum())
        aln = torch.zeros(input_lengths.item(), n_fr)
        c = 0
        for i in range(aln.size(0)):
            aln[i, c:c + int(pred_dur[i])] = 1
            c += int(pred_dur[i])
        en = d.transpose(-1, -2) @ aln.unsqueeze(0)
        if self.mp.decoder.type == 'hifigan':
            en = torch.cat([en[:, :, :1], en[:, :, :-1]], 2)
        F0_pred, N_pred = m.predictor.F0Ntrain(en, s)
        asr = t_en @ aln.unsqueeze(0)
        if self.mp.decoder.type == 'hifigan':
            asr = torch.cat([asr[:, :, :1], asr[:, :, :-1]], 2)
        out = m.decoder(asr, F0_pred, N_pred, ref.squeeze().unsqueeze(0))
        wav = out.squeeze().cpu().numpy()[..., :-50]
        return wav, {'tok': tok, 'bad_symbols': bad, 'dur_frames': pred_dur.int().tolist(),
                     'f0': F0_pred.squeeze().cpu().numpy().tolist()}
