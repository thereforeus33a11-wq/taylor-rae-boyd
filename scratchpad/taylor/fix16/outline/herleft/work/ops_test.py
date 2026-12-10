BAND = "176,185,197"
def R(n, k, a, **kw):
    d = {"n": n, "t": "reink", "k": k, "a": a, "resid": 7}
    d.update(kw); return d
T = [R("legF", "both", ["--box", "650", "1230", "870", "2210", "--pick", "690,1400", "--smooth", "80",
                        "--band", "full", "--band-width", "3", "--width-target", "3.5", "--band-color", BAND])]
STAGES = [("t", T)]
