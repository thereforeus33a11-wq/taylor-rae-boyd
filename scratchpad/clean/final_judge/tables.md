| Method | Crop | Crisp (3 raters) | Original crisp | Gain | Faithful | Artefacts | a | b | c |
|---|---|---|---|---|---|---|---|---|---|
| A_cugan | c1_face | [3, 5, 3] | [3, 4, 4] | [0, 1, -1] | [10, 8, 9] | [3, 5, 6] | FAIL | pass | FAIL |
| A_cugan | c2_ears_choker | [4, 6, 5] | [5, 4, 5] | [-1, 2, 0] | [9, 9, 9] | [4, 8, 7] | FAIL | pass | FAIL |
| A_cugan | c3_hand_cuff | [6, 8, 6] | [4, 4, 5] | [2, 4, 1] | [9, 9, 8] | [6, 8, 6] | pass | pass | FAIL |
| A_cugan | c4_belt_navel_hem | [7, 7, 5] | [3, 4, 5] | [4, 3, 0] | [9, 8, 9] | [7, 7, 7] | pass | pass | pass |
| A_cugan | c5_boot_jeanshem | [5, 7, 5] | [5, 7, 5] | [0, 0, 0] | [9, 9, 9] | [5, 7, 7] | FAIL | pass | FAIL |
| A_w2xswin | c1_face | [4, 5, 4] | [3, 4, 4] | [1, 1, 0] | [9, 9, 9] | [5, 7, 7] | FAIL | pass | FAIL |
| A_w2xswin | c2_ears_choker | [5, 4, 5] | [5, 4, 5] | [0, 0, 0] | [9, 9, 9] | [5, 7, 6] | FAIL | pass | FAIL |
| A_w2xswin | c3_hand_cuff | [3, 4, 6] | [4, 4, 5] | [-1, 0, 1] | [10, 9, 8] | [3, 7, 6] | FAIL | pass | FAIL |
| A_w2xswin | c4_belt_navel_hem | [4, 4, 5] | [3, 4, 5] | [1, 0, 0] | [9, 9, 9] | [4, 7, 7] | FAIL | pass | FAIL |
| A_w2xswin | c5_boot_jeanshem | [3, 4, 4] | [5, 7, 5] | [-2, -3, -1] | [10, 9, 9] | [4, 7, 6] | FAIL | pass | FAIL |
| B | c1_face | [9, 9, 8] | [3, 4, 4] | [6, 5, 4] | [4, 6, 6] | [7, 8, 7] | pass | FAIL | pass |
| B | c2_ears_choker | [9, 9, 8] | [5, 4, 5] | [4, 5, 3] | [4, 5, 6] | [6, 7, 6] | pass | FAIL | FAIL |
| B | c3_hand_cuff | [9, 9, 7] | [4, 4, 5] | [5, 5, 2] | [8, 8, 7] | [8, 7, 7] | pass | FAIL | pass |
| B | c4_belt_navel_hem | [9, 9, 9] | [3, 4, 5] | [6, 5, 4] | [4, 8, 7] | [7, 8, 8] | pass | FAIL | pass |
| B | c5_boot_jeanshem | [9, 9, 8] | [5, 7, 5] | [4, 2, 3] | [7, 6, 7] | [8, 7, 8] | pass | FAIL | pass |
| C | c1_face | [6, 6, 5] | [3, 4, 4] | [3, 2, 1] | [8, 7, 8] | [5, 4, 5] | pass | FAIL | FAIL |
| C | c2_ears_choker | [2, 6, 3] | [5, 4, 5] | [-3, 2, -2] | [10, 6, 8] | [2, 4, 5] | FAIL | FAIL | FAIL |
| C | c3_hand_cuff | [5, 5, 5] | [4, 4, 5] | [1, 1, 0] | [8, 6, 9] | [5, 4, 5] | FAIL | FAIL | FAIL |
| C | c4_belt_navel_hem | [5, 6, 5] | [3, 4, 5] | [2, 2, 0] | [8, 7, 8] | [4, 5, 5] | pass | FAIL | FAIL |
| C | c5_boot_jeanshem | [4, 4, 5] | [5, 7, 5] | [-1, -3, 0] | [9, 9, 9] | [4, 7, 7] | FAIL | pass | FAIL |
| D | c1_face | [5, 5, 5] | [3, 4, 4] | [2, 1, 1] | [8, 7, 9] | [5, 4, 6] | FAIL | FAIL | FAIL |
| D | c2_ears_choker | [7, 6, 5] | [5, 4, 5] | [2, 2, 0] | [8, 6, 9] | [7, 4, 6] | pass | FAIL | FAIL |
| D | c3_hand_cuff | [5, 6, 5] | [4, 4, 5] | [1, 2, 0] | [8, 9, 9] | [5, 7, 6] | FAIL | pass | FAIL |
| D | c4_belt_navel_hem | [4, 5, 4] | [3, 4, 5] | [1, 1, -1] | [9, 9, 9] | [4, 7, 7] | FAIL | pass | FAIL |
| D | c5_boot_jeanshem | [6, 4, 4] | [5, 7, 5] | [1, -3, -1] | [9, 9, 9] | [6, 7, 6] | FAIL | pass | FAIL |

| Method | Crop | IoU 1x / 2x | Edge shift px (p95) | Edges kept / new edges near old | dE00 worst region: per-pixel mean / of region means | New edge chains / new blobs (px) | (d) |
|---|---|---|---|---|---|---|---|
| original_lanczos2x | c1_face | 0.9999 / 1.0 | 0.039 (0.0) | 0.992 / 0.998 | 0.78 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c2_ears_choker | 0.9993 / 1.0 | 0.042 (0.0) | 0.992 / 0.997 | 0.94 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c3_hand_cuff | 0.9986 / 1.0 | 0.026 (0.0) | 0.999 / 0.998 | 0.86 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c4_belt_navel_hem | 0.9991 / 1.0 | 0.046 (0.0) | 0.984 / 0.993 | 0.33 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c5_boot_jeanshem | 0.9992 / 1.0 | 0.054 (0.0) | 0.989 / 0.999 | 0.91 / - | 0 / 0 (0) | pass |
| A_cugan | c1_face | 0.9999 / 0.9998 | 0.17 (1.0) | 0.98 / 0.983 | 5.31 / 1.75 | 0 / 0 (0) | FAIL |
| A_cugan | c2_ears_choker | 0.9989 / 0.9993 | 0.133 (1.0) | 0.986 / 0.999 | 3.75 / 1.37 | 0 / 0 (0) | FAIL |
| A_cugan | c3_hand_cuff | 0.9967 / 0.9983 | 0.114 (1.0) | 0.98 / 1.0 | 3.84 / 2.13 | 0 / 0 (0) | FAIL |
| A_cugan | c4_belt_navel_hem | 0.9991 / 1.0 | 0.453 (2.0) | 0.985 / 0.864 | 7.36 / 1.66 | 4 / 0 (56) | FAIL |
| A_cugan | c5_boot_jeanshem | 0.997 / 0.9991 | 0.212 (1.0) | 0.97 / 0.976 | 3.95 / 1.98 | 0 / 0 (0) | FAIL |
| A_w2xswin | c1_face | 1.0 / 0.9999 | 0.011 (0.0) | 1.0 / 1.0 | 0.25 / 0.04 | 0 / 0 (0) | pass |
| A_w2xswin | c2_ears_choker | 0.999 / 0.9994 | 0.008 (0.0) | 1.0 / 1.0 | 0.23 / 0.03 | 0 / 0 (0) | pass |
| A_w2xswin | c3_hand_cuff | 0.997 / 0.9996 | 0.008 (0.0) | 1.0 / 1.0 | 0.19 / 0.04 | 0 / 0 (0) | pass |
| A_w2xswin | c4_belt_navel_hem | 0.9991 / 1.0 | 0.015 (0.0) | 0.989 / 0.999 | 0.07 / 0.02 | 0 / 0 (0) | pass |
| A_w2xswin | c5_boot_jeanshem | 0.9982 / 0.9998 | 0.014 (0.0) | 1.0 / 1.0 | 0.35 / 0.13 | 0 / 0 (0) | pass |
| B | c1_face | 0.9989 / 0.9988 | 0.427 (2.0) | 0.973 / 0.948 | 9.59 / 1.88 | 4 / 0 (52) | FAIL |
| B | c2_ears_choker | 0.9972 / 0.9966 | 0.347 (1.41) | 0.985 / 0.944 | 9.82 / 2.48 | 1 / 0 (14) | FAIL |
| B | c3_hand_cuff | 0.9916 / 0.9937 | 0.251 (1.0) | 0.972 / 0.974 | 5.92 / 1.25 | 1 / 0 (26) | FAIL |
| B | c4_belt_navel_hem | 0.9991 / 1.0 | 0.623 (2.24) | 0.985 / 0.736 | 7.17 / 0.99 | 9 / 2 (293) | FAIL |
| B | c5_boot_jeanshem | 0.9941 / 0.9954 | 0.437 (1.41) | 0.991 / 0.867 | 9.4 / 0.49 | 6 / 0 (66) | FAIL |
| C | c1_face | 0.9938 / 0.9937 | 0.222 (1.0) | 0.986 / 0.968 | 5.91 / 1.66 | 4 / 2 (189) | FAIL |
| C | c2_ears_choker | 0.9852 / 0.9847 | 0.283 (1.41) | 0.989 / 0.973 | 6.52 / 1.39 | 7 / 5 (306) | FAIL |
| C | c3_hand_cuff | 0.9864 / 0.9815 | 0.313 (1.0) | 0.989 / 0.985 | 9.01 / 2.15 | 1 / 0 (8) | FAIL |
| C | c4_belt_navel_hem | 0.9991 / 1.0 | 0.276 (1.41) | 0.977 / 0.955 | 5.97 / 2.25 | 9 / 0 (130) | FAIL |
| C | c5_boot_jeanshem | 0.9949 / 0.9916 | 0.244 (1.0) | 0.995 / 0.984 | 11.73 / 2.06 | 0 / 0 (0) | FAIL |
| D | c1_face | 0.9938 / 0.9937 | 0.187 (1.0) | 0.984 / 0.977 | 4.4 / 1.91 | 3 / 2 (177) | FAIL |
| D | c2_ears_choker | 0.9852 / 0.9847 | 0.25 (1.41) | 0.992 / 0.979 | 5.59 / 1.6 | 6 / 5 (294) | FAIL |
| D | c3_hand_cuff | 0.9864 / 0.9815 | 0.253 (1.0) | 0.985 / 0.996 | 6.34 / 3.14 | 0 / 0 (0) | FAIL |
| D | c4_belt_navel_hem | 0.9991 / 1.0 | 0.217 (1.0) | 0.978 / 0.944 | 2.05 / 0.8 | 0 / 0 (0) | pass |
| D | c5_boot_jeanshem | 0.9949 / 0.9916 | 0.344 (1.0) | 0.986 / 0.951 | 11.37 / 3.27 | 0 / 0 (0) | FAIL |