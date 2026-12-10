B = ["--band", "full", "--band-width", "6.5", "--band-color", "176,185,197"]
STAGES = [("t1", [
  {"n": "Lout", "t": "reink", "k": "both", "resid": 7, "a": ["--box", "540", "1290", "660", "2250", "--pick", "576,1800", "--smooth", "80"] + B},
  {"n": "Lin", "t": "reink", "k": "both", "resid": 7, "a": ["--box", "680", "1290", "800", "2200", "--pick", "731,1800", "--smooth", "80"] + B},
  {"n": "Rin", "t": "reink", "k": "both", "resid": 7, "a": ["--box", "800", "1290", "930", "2200", "--pick", "871,1800", "--smooth", "80"] + B},
  {"n": "Rout", "t": "reink", "k": "both", "resid": 7, "a": ["--box", "960", "1290", "1080", "2250", "--pick", "1031,1800", "--smooth", "80"] + B},
  {"n": "RkneeStroke", "t": "reink", "k": "both", "pzone": ["Rin"], "a": ["--box", "852", "1610", "900", "1765", "--pick", "876,1700", "--mode", "center", "--smooth", "30"]},
])]
