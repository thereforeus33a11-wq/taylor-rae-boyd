# Error table (route B, 3D proxy) - NOT CANON study numbers

px in the aligned 1664 x 2496 frames. `drawn` = where the current image draws the item (u, v).
`frontlift` = anchor picked on the front and lifted onto the proxy surface (proxy only).
`rec` = recommended anchor (front pick + depth from one profile, mirrored for the twin; proxy only for limbs). `(fit)` = that view supplied the depth, so du is ~0 by construction and is NOT a test; the tests are the back view, the mirror-pair table and the leave-one-out table.
`du` = drawn u - predicted u (depth placement error). `dv` = drawn row - canon front row (the drawings' row drift; same for both anchors).
`vis_ok` = proxy visibility agrees with the drawing (recommended anchor); `frontlift_vis_ok` = same for the front-only lift.

| anchor | view | drawn | frontlift pred | frontlift du | rec pred | rec du | dv | rec visible | vis ok | frontlift vis ok | rec provenance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| septum_ring | hisleft | (687, 425.5) | (691.5, 434.0) | -4.5 | (687.2, 434.0) | -0.2 (fit) | -8.5 | True | True | True | front + mean of both profiles |
| septum_ring | back | hidden | (821.0, 434.0) |  | (821.0, 434.0) |  |  | False | True | True | front + mean of both profiles |
| septum_ring | hisright | (969.5, 405.5) | (965.5, 434.0) | 4.0 | (969.8, 434.0) | -0.2 (fit) | -28.5 | True | True | True | front + mean of both profiles |
| brow_barbell_L | hisleft | (756.7, 302.4) | (715.3, 319.0) | 41.4 | (756.7, 319.0) | 0.0 (fit) | -16.6 | False | False | True | front + his-left (two-view) |
| brow_barbell_L | back | hidden | (738.5, 319.0) |  | (738.5, 319.0) |  |  | False | True | True | front + his-left (two-view) |
| brow_barbell_L | hisright | hidden | (941.7, 319.0) |  | (900.3, 319.0) |  |  | False | True | True | front + his-left (two-view) |
| vampire_bite_R | hisleft | hidden | (720.2, 472.0) |  | (712.9, 472.0) |  |  | True | False | False | front + his-right (two-view) |
| vampire_bite_R | back | hidden | (836.0, 472.0) |  | (836.0, 472.0) |  |  | False | True | True | front + his-right (two-view) |
| vampire_bite_R | hisright | (944.1, 445.7) | (936.8, 472.0) | 7.3 | (944.1, 472.0) | 0.0 (fit) | -26.3 | True | True | True | front + his-right (two-view) |
| vampire_bite_L | hisleft | (706.8, 468.0) | (715.5, 469.0) | -8.7 | (706.8, 469.0) | 0.0 (fit) | -1.0 | True | True | True | front + his-left (two-view) |
| vampire_bite_L | back | hidden | (802.0, 469.0) |  | (802.0, 469.0) |  |  | False | True | True | front + his-left (two-view) |
| vampire_bite_L | hisright | hidden | (941.5, 469.0) |  | (950.2, 469.0) |  |  | True | False | False | front + his-left (two-view) |
| helix_ball_L | hisleft | (925, 341) | (850.5, 361.0) | 74.5 | (925.0, 361.0) | 0.0 (fit) | -20.0 | True | True | True | front + his-left (two-view) |
| helix_ball_L | back | (700, 309) | (658.0, 361.0) | 42.0 | (658.0, 361.0) | 42.0 | -52.0 | True | True | True | front + his-left (two-view) |
| helix_ball_L | hisright | hidden | (806.5, 361.0) |  | (732.0, 361.0) |  |  | False | True | True | front + his-left (two-view) |
| mid_helix_hoop_L | hisleft | (919, 372) | (831.0, 387.0) | 88.0 | (919.0, 387.0) | 0.0 (fit) | -15.0 | True | True | True | front + his-left (two-view) |
| mid_helix_hoop_L | back | (700, 337) | (663.0, 387.0) | 37.0 | (663.0, 387.0) | 37.0 | -50.0 | True | True | True | front + his-left (two-view) |
| mid_helix_hoop_L | hisright | hidden | (826.0, 387.0) |  | (738.0, 387.0) |  |  | False | True | True | front + his-left (two-view) |
| lobe_hoop_L | hisleft | (872.5, 420.5) | (820.0, 429.0) | 52.5 | (872.5, 429.0) | 0.0 (fit) | -8.5 | True | True | True | front + his-left (two-view) |
| lobe_hoop_L | back | (726, 375.5) | (699.0, 429.0) | 27.0 | (699.0, 429.0) | 27.0 | -53.5 | True | True | True | front + his-left (two-view) |
| lobe_hoop_L | hisright | hidden | (837.0, 429.0) |  | (784.5, 429.0) |  |  | False | True | True | front + his-left (two-view) |
| rim_hoop_R | hisleft | hidden | (821.5, 412.0) |  | (917.0, 412.0) |  |  | False | True | True | front + his-right (two-view) |
| rim_hoop_R | back | (969.5, 392) | (966.0, 412.0) | 3.5 | (966.0, 412.0) | 3.5 | -20.0 | True | True | True | front + his-right (two-view) |
| rim_hoop_R | hisright | (740, 372) | (835.5, 412.0) | -95.5 | (740.0, 412.0) | 0.0 (fit) | -40.0 | True | True | True | front + his-right (two-view) |
| lobe_hoop_R | hisleft | hidden | (817.0, 449.0) |  | (874.5, 449.0) |  |  | False | True | True | front + his-right (two-view) |
| lobe_hoop_R | back | (938, 415.5) | (927.0, 449.0) | 11.0 | (927.0, 449.0) | 11.0 | -33.5 | True | True | True | front + his-right (two-view) |
| lobe_hoop_R | hisright | (782.5, 399) | (840.0, 449.0) | -57.5 | (782.5, 449.0) | 0.0 (fit) | -50.0 | True | True | True | front + his-right (two-view) |
| choker_front_centre | hisleft | (None, 515) | (809.8, 529.0) |  | (809.8, 529.0) |  | -14.0 | True | True | True | front + proxy (front lift); profiles disagree on the neck row, so only the proxy is used |
| choker_front_centre | back | n/a | (810.0, 529.0) |  | (810.0, 529.0) |  |  | False |  |  | front + proxy (front lift); profiles disagree on the neck row, so only the proxy is used |
| choker_front_centre | hisright | (None, 493) | (847.2, 529.0) |  | (847.2, 529.0) |  | -36.0 | True | True | True | front + proxy (front lift); profiles disagree on the neck row, so only the proxy is used |
| nipple_R | hisleft | n/a | (644.5, 744.0) |  | (634.5, 744.0) |  |  | True |  |  | front pick (estimate) + mean chest-apex depth of both profiles |
| nipple_R | back | hidden | (894.0, 744.0) |  | (894.0, 744.0) |  |  | False | True | True | front pick (estimate) + mean chest-apex depth of both profiles |
| nipple_R | hisright | (1017, 715) | (1012.5, 744.0) | 4.5 | (1022.5, 744.0) | -5.5 (fit) | -29.0 | True | True | True | front pick (estimate) + mean chest-apex depth of both profiles |
| nipple_L | hisleft | (629, 750) | (644.5, 744.0) | -15.5 | (634.5, 744.0) | -5.5 (fit) | 6.0 | True | True | True | front pick (estimate) + mean chest-apex depth of both profiles |
| nipple_L | back | hidden | (739.0, 744.0) |  | (739.0, 744.0) |  |  | False | True | True | front pick (estimate) + mean chest-apex depth of both profiles |
| nipple_L | hisright | n/a | (1012.5, 744.0) |  | (1022.5, 744.0) |  |  | True |  |  | front pick (estimate) + mean chest-apex depth of both profiles |
| navel_skull | hisleft | (680, 1000) | (679.6, 984.0) | 0.4 | (679.6, 984.0) | 0.4 (fit) | 16.0 | True | True | True | front + proxy front lift (agrees with his-left within 1 px; the his-right charm is an open defect, so it is not averaged in) |
| navel_skull | back | hidden | (822.0, 984.0) |  | (822.0, 984.0) |  |  | False | True | True | front + proxy front lift (agrees with his-left within 1 px; the his-right charm is an open defect, so it is not averaged in) |
| navel_skull | hisright | (960, 976) | (977.4, 984.0) | -17.4 | (977.4, 984.0) | -17.4 (fit) | -8.0 | True | True | True | front + proxy front lift (agrees with his-left within 1 px; the his-right charm is an open defect, so it is not averaged in) |
| glove_cuff_R | hisleft | hidden | (836.0, 1097.0) |  | (836.0, 1097.0) |  |  | False | True | True | front + proxy (axis lift); side views not used (arm/leg pose differs between views) |
| glove_cuff_R | back | (1237, 1105) | (1258.0, 1097.0) | -21.0 | (1258.0, 1097.0) | -21.0 | 8.0 | True | True | True | front + proxy (axis lift); side views not used (arm/leg pose differs between views) |
| glove_cuff_R | hisright | (779, 1103) | (821.0, 1097.0) | -42.0 | (821.0, 1097.0) | -42.0 | 6.0 | True | True | True | front + proxy (axis lift); side views not used (arm/leg pose differs between views) |
| glove_cuff_L | hisleft | (902, 1218) | (836.0, 1097.0) | 66.0 | (836.0, 1097.0) | 66.0 | 121.0 | True | True | True | front + proxy (axis lift); side views not used (arm/leg pose differs between views) |
| glove_cuff_L | back | (408, 1107) | (393.0, 1097.0) | 15.0 | (393.0, 1097.0) | 15.0 | 10.0 | True | True | True | front + proxy (axis lift); side views not used (arm/leg pose differs between views) |
| glove_cuff_L | hisright | hidden | (821.0, 1097.0) |  | (821.0, 1097.0) |  |  | False | True | True | front + proxy (axis lift); side views not used (arm/leg pose differs between views) |
| boot_collar_R | hisleft | n/a | (901.5, 2002.0) |  | (901.5, 2002.0) |  |  | False |  |  | front + proxy (axis lift); side views not used (arm/leg pose differs between views) |
| boot_collar_R | back | (1022.5, 2017) | (1025.0, 2002.0) | -2.5 | (1025.0, 2002.0) | -2.5 | 15.0 | True | True | True | front + proxy (axis lift); side views not used (arm/leg pose differs between views) |
| boot_collar_R | hisright | (760.5, 2028) | (755.5, 2002.0) | 5.0 | (755.5, 2002.0) | 5.0 | 26.0 | True | True | True | front + proxy (axis lift); side views not used (arm/leg pose differs between views) |
| boot_collar_L | hisleft | (888.5, 2020) | (901.5, 2002.0) | -13.0 | (901.5, 2002.0) | -13.0 | 18.0 | True | True | True | front + proxy (axis lift); side views not used (arm/leg pose differs between views) |
| boot_collar_L | back | (632, 2017) | (629.5, 2002.0) | 2.5 | (629.5, 2002.0) | 2.5 | 15.0 | True | True | True | front + proxy (axis lift); side views not used (arm/leg pose differs between views) |
| boot_collar_L | hisright | n/a | (755.5, 2002.0) |  | (755.5, 2002.0) |  |  | False |  |  | front + proxy (axis lift); side views not used (arm/leg pose differs between views) |
| choker front centre (ring) | hisleft | (-, 515) |  |  | (806.5, 529.0) |  | -14.0 | True | True |  | proxy ring |
| choker back centre (ring) | hisleft | (-, 498.5) |  |  | (924.5, 513.0) |  | -14.5 | True | True |  | proxy ring |
| choker front centre (ring) | hisright | (-, 493) |  |  | (850.5, 529.0) |  | -36.0 | True | True |  | proxy ring |
| choker back centre (ring) | hisright | (-, 478) |  |  | (732.5, 513.0) |  | -35.0 | True | True |  | proxy ring |
| choker back centre (ring) | back | (-, 479.5) |  |  | (786.0, 513.0) |  | -33.5 | True | True |  | proxy ring |

## Mirror-pair test (depth from one profile predicts the twin in the other profile)

| source (view) | target (view) | Z source | pred u | drawn u | du | drawn row - front row |
|---|---|---|---|---|---|---|
| lobe_hoop_L (hisleft) | lobe_hoop_R (hisright) | -48.5 | 784.5 | 782.5 | -2.0 | -50 |
| lobe_hoop_R (hisright) | lobe_hoop_L (hisleft) | -50.5 | 874.5 | 872.5 | -2.0 | -8.5 |
| vampire_bite_L (hisleft) | vampire_bite_R (hisright) | 117.2 | 950.2 | 944.1 | -6.1 | -26.3 |
| vampire_bite_R (hisright) | vampire_bite_L (hisleft) | 111.1 | 712.9 | 706.8 | -6.1 | -1.0 |
| nipple_L (hisleft) | nipple_R (hisright) | 195.0 | 1028.0 | 1017 | -11.0 | -29 |
| nipple_R (hisright) | nipple_L (hisleft) | 184.0 | 640.0 | 629 | -11.0 | 6 |
| glove_cuff_L (hisleft) | glove_cuff_R (hisright) | -78.0 | 755.0 | 779 | 24.0 | 6 |
| glove_cuff_R (hisright) | glove_cuff_L (hisleft) | -54.0 | 878.0 | 902 | 24.0 | 121 |
| mid_helix_hoop_L (hisleft) | rim_hoop_R (hisright) | -95.0 | 738.0 | 740 | 2.0 | -40 |
| rim_hoop_R (hisright) | mid_helix_hoop_L (hisleft) | -93.0 | 917.0 | 919 | 2.0 | -15 |

## Head rows: per-view rigid offset of the head items vs the canon front

| view | median dv (px) | max residual after removing it (px) |
|---|---|---|
| hisleft | -11.8 | 10.8 |
| hisright | -34.2 | 15.8 |
| back | -50.0 | 30.0 |
| hisleft_v2 | -10.2 | 9.1 |
| hisright_v2 | -35.2 | 10.8 |

## Leave-one-profile-out (proxy built without the view it predicts; front-only lift)

| anchor | view | built from | pred | drawn | du | dv | visible pred | vis ok |
|---|---|---|---|---|---|---|---|---|
| septum_ring | hisright | front+back+hisleft | (977.5, 434.0) | (969.5, 405.5) | -8.0 | -28.5 | True | True |
| brow_barbell_L | hisright | front+back+hisleft | (, ) | hidden |  |  | False | True |
| vampire_bite_R | hisright | front+back+hisleft | (942.9, 472.0) | (944.1, 445.7) | 1.2 | -26.3 | True | True |
| vampire_bite_L | hisright | front+back+hisleft | (, ) | hidden |  |  | True | False |
| helix_ball_L | hisright | front+back+hisleft | (, ) | hidden |  |  | False | True |
| mid_helix_hoop_L | hisright | front+back+hisleft | (, ) | hidden |  |  | False | True |
| lobe_hoop_L | hisright | front+back+hisleft | (, ) | hidden |  |  | False | True |
| rim_hoop_R | hisright | front+back+hisleft | (837.5, 412.0) | (740, 372) | -97.5 | -40.0 | True | True |
| lobe_hoop_R | hisright | front+back+hisleft | (835.5, 449.0) | (782.5, 399) | -53.0 | -50.0 | True | True |
| choker_front_centre | hisright | front+back+hisleft | (853.0, 529.0) | (None, 493) | None | -36.0 | True | True |
| nipple_R | hisright | front+back+hisleft | (1028.5, 744.0) | (1017, 715) | -11.5 | -29.0 | True | True |
| navel_skull | hisright | front+back+hisleft | (977.4, 984.0) | (960, 976) | -17.4 | -8.0 | True | True |
| glove_cuff_R | hisright | front+back+hisleft | (821.0, 1097.0) | (779, 1103) | -42.0 | 6.0 | True | True |
| glove_cuff_L | hisright | front+back+hisleft | (, ) | hidden |  |  | False | True |
| boot_collar_R | hisright | front+back+hisleft | (766.5, 2002.0) | (760.5, 2028) | -6.0 | 26.0 | True | True |
| septum_ring | hisleft | front+back+hisright | (691.5, 434.0) | (687, 425.5) | -4.5 | -8.5 | True | True |
| brow_barbell_L | hisleft | front+back+hisright | (726.1, 319.0) | (756.7, 302.4) | 30.6 | -16.6 | True | True |
| vampire_bite_R | hisleft | front+back+hisright | (, ) | hidden |  |  | True | False |
| vampire_bite_L | hisleft | front+back+hisright | (715.5, 469.0) | (706.8, 468.0) | -8.7 | -1.0 | True | True |
| helix_ball_L | hisleft | front+back+hisright | (850.5, 361.0) | (925, 341) | 74.5 | -20.0 | True | True |
| mid_helix_hoop_L | hisleft | front+back+hisright | (823.0, 387.0) | (919, 372) | 96.0 | -15.0 | True | True |
| lobe_hoop_L | hisleft | front+back+hisright | (820.0, 429.0) | (872.5, 420.5) | 52.5 | -8.5 | True | True |
| rim_hoop_R | hisleft | front+back+hisright | (, ) | hidden |  |  | False | True |
| lobe_hoop_R | hisleft | front+back+hisright | (, ) | hidden |  |  | False | True |
| choker_front_centre | hisleft | front+back+hisright | (809.8, 529.0) | (None, 515) | None | -14.0 | True | True |
| nipple_L | hisleft | front+back+hisright | (644.5, 744.0) | (629, 750) | -15.5 | 6.0 | True | True |
| navel_skull | hisleft | front+back+hisright | (667.6, 984.0) | (680, 1000) | 12.4 | 16.0 | True | True |
| glove_cuff_R | hisleft | front+back+hisright | (, ) | hidden |  |  | False | True |
| glove_cuff_L | hisleft | front+back+hisright | (843.5, 1097.0) | (902, 1218) | 58.5 | 121.0 | True | True |
| boot_collar_L | hisleft | front+back+hisright | (901.5, 2002.0) | (888.5, 2020) | -13.0 | 18.0 | True | True |
