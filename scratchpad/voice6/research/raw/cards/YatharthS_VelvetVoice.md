---
license: cc-by-4.0
language:
- en
pipeline_tag: text-to-speech
tags:
- tts
- velvetvoice
---

# VelvetVoice
<p align="center">
  <a href="https://github.com/ysharma3501/VelvetVoice">
    <img src="https://img.shields.io/badge/GitHub-Repository-181717?logo=github&logoColor=white" alt="GitHub Repository">
  </a>
  &nbsp;
  <a href="https://huggingface.co/YatharthS/VelvetVoice">
    <img src="https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-Model-FFD21E" alt="Hugging Face Model">
  </a>
  &nbsp;
  <a href="https://colab.research.google.com/drive/1NpWVqZz1OkqQqregF9VystcBgrwHlVJy">
    <img src="https://img.shields.io/badge/Colab-Notebook-F9AB00?logo=googlecolab&logoColor=white" alt="Colab Notebook">
  </a>
</p>

VelvetVoice is a lightweight, high-speed Text-to-Speech model built on a 1-step flow-matching architecture. It supports voice cloning, low-latency streaming along with unique features such as text-prompted voice generation and complex text normalization.

## Main Features

- Fast & Lightweight: Runs at 60x–600x realtime on GPU (2x–20x on CPU) in ~250 MB to <2 GB RAM.
- Flexible Voice Control: Supports voice cloning, preset characters, and text-prompted voices (emotion, pitch, timbre, speed).
- Neural Text Normalization: Converts complex symbols and formatting into natural speech.


#### Simple code usage
```python
from velvet_tts import VelvetVoice

velvet = VelvetVoice(
    bundle="small",  # "small" or "mini"
    device="cpu",    # "cpu" or "cuda"
    flow_gain=1.0,
)

text = "Hey, this is VelvetVoice!"
voice_name = "azelma"

## Saves to output_path
audio = velvet.gen(text, voice=voice_name, output_path="output.wav")
```

Please check the [repo](https://github.com/ysharma3501/VelvetVoice.git) for more detailed usage(voice cloning, text-prompt voice generation, complex text normalization, streaming, etc.)



# Acknowledgements
- [Pocket-TTS](https://github.com/kyutai-labs/pocket-tts.git) for their excellent code and model.
- [MioCodec](https://github.com/Aratako/MioCodec.git) for their great codec.
- [Granite-R2-small](https://huggingface.co/ibm-granite/granite-embedding-small-english-r2) for their fantastic retrieval model.
- [MNN-Pocket](https://huggingface.co/taobao-mnn/MNN-Pocket-0.3B) for their wonderful small LM.
  
## Final Notes

The model and code are licensed under the CC-BY-4.0 and Apache 2.0 license respectively, they permit research, personal, and commercial uses given attribution. See LICENSE for details.

Stars/Likes would be appreciated, thank you.

Email: yatharthsharma3501@gmail.com