# Pixel boxes (x0, y0, x1, y1), full-resolution canon coordinates (1664 x 2496).
# Numbering matches BASELINE.md "What drives the young read".
FRONT = {
 1: ("head+hair mass",            [(620, 72, 1040, 505)]),
 2: ("big eyes / big irises",     [(735, 352, 803, 398), (864, 342, 942, 393)]),
 3: ("heavy face blush band",     [(731, 380, 945, 450)]),
 4: ("short lower face, V chin",  [(760, 432, 935, 507)]),
 5: ("pout",                      [(815, 447, 868, 470)]),
 6: ("thin short neck",           [(790, 505, 910, 585)]),
 7: ("narrow soft shoulders",     [(608, 545, 722, 660), (938, 545, 1066, 660)]),
 8: ("no adult anatomy (skin)",   [(720, 540, 1010, 625), (690, 860, 995, 995)]),
 9: ("soft pink hands",           [(221, 1090, 410, 1292), (1258, 1090, 1455, 1290)]),
}
HISLEFT = {
 1: ("head+hair mass",            [(609, 72, 1041, 501)]),
 2: ("big eye",                   [(705, 326, 772, 372)]),
 3: ("heavy face blush",          [(666, 330, 815, 479)]),
 4: ("short lower face, small chin", [(655, 400, 760, 505)]),
 5: ("pout (lips pushed forward)",[(678, 434, 712, 468)]),
 6: ("thin short neck",           [(795, 480, 935, 545)]),
 7: ("soft shoulder",             [(780, 520, 965, 663)]),
 8: ("no adult anatomy (skin)",   [(660, 880, 800, 995)]),
 9: ("soft pink hand",            [(800, 1200, 1000, 1460)]),
}
# Areas no option may change (byte-identical checks).
PROTECT_FRONT = [(600, 1000, 1100, 1340)]          # open fly, pubic hair, zipper, crotch: leave exactly as is
PROTECT_HISLEFT = [(600, 1000, 790, 1340)]          # same zone in profile (open fly flap and crotch front)
CHEST_TEE_FRONT = (640, 600, 1030, 850)             # tee-fabric pixels here stay byte-identical (chest job merges later)
CHEST_TEE_HISLEFT = (580, 590, 840, 850)
