#!/bin/bash
# look_G.sh [methods...]: the 1x / 2x / 4x / 8x look sheets for trial G (coords in final 1x)
G=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/trial_G
V=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/venv/bin/python
Z="$V -I $G/code/zoom_G.py"
M=${*:-orig E G1 G2 GE}
L=$G/look; mkdir -p $L; cd /tmp
# 1x (whole crops)
$Z c1_face 860 240 1080 470 1 $L/x1_face.png $M &
$Z c2_ears_choker 820 370 1100 545 1 $L/x1_choker.png $M &
$Z c3_hand_cuff 130 1130 480 1460 1 $L/x1_hand.png $M &
$Z c4_belt_navel_hem 760 990 1140 1270 1 $L/x1_belt.png $M &
$Z c5_boot_jeanshem 940 2380 1220 2850 1 $L/x1_boot.png $M &
wait
# 2x
$Z c1_face 880 260 1080 450 2 $L/z2_face.png $M &
$Z c3_hand_cuff 130 1130 480 1460 2 $L/z2_hand.png $M &
$Z c4_belt_navel_hem 860 1040 1060 1270 2 $L/z2_belt.png $M &
$Z c5_boot_jeanshem 940 2560 1220 2850 2 $L/z2_boot.png $M &
wait
# 4x
$Z c1_face 990 310 1075 355 4 $L/z4_eye.png $M &
$Z c1_face 885 395 995 440 4 $L/z4_mouth.png $M &
$Z c2_ears_choker 870 492 1050 528 4 $L/z4_choker.png $M &
$Z c3_hand_cuff 300 1150 460 1262 4 $L/z4_cuff.png $M &
$Z c4_belt_navel_hem 912 1062 982 1150 4 $L/z4_navel.png $M &
$Z c4_belt_navel_hem 898 1175 992 1264 4 $L/z4_buckle.png $M &
$Z c5_boot_jeanshem 960 2740 1110 2850 4 $L/z4_toe.png $M &
wait
# 8x
$Z c1_face 1020 270 1050 300 8 $L/z8_brow.png $M &
$Z c1_face 913 382 945 410 8 $L/z8_nose.png $M &
$Z c1_face 950 405 990 438 8 $L/z8_fang.png $M &
$Z c1_face 990 355 1030 385 8 $L/z8_freckles.png $M &
$Z c1_face 1035 310 1075 335 8 $L/z8_lashes.png $M &
$Z c2_ears_choker 838 410 870 465 8 $L/z8_rear.png $M &
$Z c2_ears_choker 940 497 972 525 8 $L/z8_stud.png $M &
$Z c3_hand_cuff 365 1192 400 1226 8 $L/z8_dome.png $M &
$Z c4_belt_navel_hem 930 1066 962 1108 8 $L/z8_navelballs.png $M &
$Z c4_belt_navel_hem 900 1210 940 1230 8 $L/z8_prong.png $M &
$Z c5_boot_jeanshem 1040 2560 1080 2590 8 $L/z8_jeanshem.png $M &
wait
