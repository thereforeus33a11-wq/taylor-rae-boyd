---
configs:
- config_name: default
  data_files:
  - split: train
    path: data/train-*
dataset_info:
  features:
  - name: speaker_id
    dtype: string
  - name: audio
    dtype:
      audio:
        sampling_rate: 48000
  - name: file
    dtype: string
  - name: text
    dtype: string
  - name: text_id
    dtype: string
  - name: age
    dtype: string
  - name: gender
    dtype: string
  - name: accent
    dtype: string
  - name: region
    dtype: string
  - name: comment
    dtype: string
  splits:
  - name: train
    num_bytes: 13244661397.632
    num_examples: 88156
  download_size: 11715533521
  dataset_size: 13244661397.632
---
# Dataset Card for "vctk"

[More Information needed](https://github.com/huggingface/datasets/blob/main/CONTRIBUTING.md#how-to-contribute-to-the-dataset-cards)