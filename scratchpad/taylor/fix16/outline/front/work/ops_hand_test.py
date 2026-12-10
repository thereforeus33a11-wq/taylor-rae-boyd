HE = ["--smooth", "20", "--band", "off", "--width-target", "3.4", "--ink-color", "7,6,6"]
HC = ["--smooth", "16", "--width-target", "2.4", "--ink-color", "7,6,6"]
STAGES = [("arms", []), ("handtest", [
  {"n": "LhandB", "t": "auto", "k": "bare", "box": [440, 1046, 562, 1310], "edge": HE, "center": HC, "pzone_all": True},
])]
