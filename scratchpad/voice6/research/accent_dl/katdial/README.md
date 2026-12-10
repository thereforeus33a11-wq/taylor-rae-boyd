# KAtDial

KAtDial is a linguistically grounded phonological rules for accent control. By applying targeted phonological transformations, we provide an interpretable "lever" to shift accents (e.g., US to UK) while probing the interaction between explicit linguistic rules and latent speaker embeddings.

[Paper](https://arxiv.org/pdf/2601.14417)   
[Sample](https://sav-eng.github.io/icassp_samples)

🚀 **Highlights**
1. **Linguistic Probes:** Targeted rules for Flapping, Rhoticity, and Vowel Correspondence (using the Misaki phoneme set).
2. **Novel Metric (PSR):** Introduces the Phoneme Shift Rate, a metric to quantify how much speaker embeddings "overwrite" or "reinforce" phoneme-level inputs.
3. **Disentanglement Analysis:** Tools to evaluate the balance between data-driven representations and rule-based control.

---

## 🔧 Features

- ✅ Rule-based US→UK IPA conversion
  - Rhoticity (r-dropping)
  - Flapping (e.g., *city*)
  - Vowel shifts (e.g., *cot*, *bath*)

---

## 🧠 Code

- `us_to_uk_phonology_KAtDial.py` — Core rule engine that applies regex-based transformations to Misaki phoneme strings

---

## 📚 Citation

If you use KAtDial, please cite:

```bibtex
@article{lertpetchpun2026quantifying,
  title={Quantifying Speaker Embedding Phonological Rule Interactions in Accented Speech Synthesis},
  author={Lertpetchpun, Thanathai and Lee, Yoonjeong and Trachu, Thanapat and Lee, Jihwan and Feng, Tiantian and Byrd, Dani and Narayanan, Shrikanth},
  journal={To be published in ICASSP2026},
  year={2026}
}
```

---

## 📜 License

This project is licensed under the terms of the [MIT License](LICENSE).

You are free to use, modify, and distribute this software in academic, commercial, or personal projects, provided that proper attribution is given.
