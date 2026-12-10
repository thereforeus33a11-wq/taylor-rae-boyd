"""Make Taylor's turnaround views with Venice's multi-edit endpoint.

  python gen.py <view> <model>[:n] [<model>[:n] ...]   [--refs a.png,b.png,...] [--ratio 2:3] [--res 2K]

The view is front, side_left, side_right or back. Reference images come from refs/, or from
--refs (paths), in the order the prompt names them. Results go to out/<view>__<model>__<k>.png, and
every call is logged to out/log.jsonl. The Venice key is never read here: the session's network
proxy adds it to every request to api.venice.ai, so the header carries a placeholder.
"""
import base64, concurrent.futures as cf, io, json, os, sys, time, urllib.error, urllib.request
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "https://api.venice.ai/api/v1/image/multi-edit"
HDR = {"Authorization": "Bearer proxy-injected", "User-Agent": "kyoko-refs/1.0", "Content-Type": "application/json"}
MODELS = json.load(open(os.path.join(HERE, "..", "venice_inpaint_models.json")))["data"]
SPEC = {m["id"]: m["model_spec"].get("constraints", {}) for m in MODELS}

DESC = (
    "She is an adult woman in her early twenties with a slim, athletic, toned build: small bust, narrow waist, "
    "defined abs, long toned legs, round firm butt. Deep warm caramel-brown tan skin. "
    "HAIR: long loose platinum pale-butter blonde hair reaching mid-back, slightly windswept, one antenna strand (ahoge) "
    "curling up from the crown, long side-swept bangs with one strand falling down across her face between her eyes. "
    "A red sun visor worn low on her forehead, short brim with a darker red underside, hair spilling over the top of the band. "
    "FACE: glowing cyan-turquoise eyes with a white four-point star sparkle in each, sharp black winged eyeliner, thin dark "
    "slightly arched brows, freckles across both cheeks and the bridge of her nose, light blush, one small fang showing at "
    "the corner of her upper lip. "
    "SKIN DETAILS: freckles scattered on her shoulders and on the backs of her upper thighs along the shorts' edge; tan lines "
    "showing as paler skin just inside the shorts' hem; a tan band-aid across her RIGHT knee; navel piercing with a small "
    "silver ball above the navel and a red gem in a silver setting below it. "
    "OUTFIT: white cropped ringer tee that covers her chest and ends just below it, leaving her midriff bare, with red V-neck "
    "trim, short white sleeves with red and cream bands at the cuffs, a red band along the hem, and a red \"JIM'S DELIVERY\" "
    "logo on her left chest; a dark-red delivery backpack with straps over both shoulders; red fingerless cycling gloves "
    "with darker red wristbands; light-wash blue denim micro shorts worn low on the hips, fully buttoned, silver button, "
    "folded light-blue hem; dark maroon flip-flops."
)

COMMON = (
    "Plain flat light-grey background, no bicycle, no basket, no bags other than her backpack, no props, no text other "
    "than the logo on her shirt, no panel borders, no watermark. Even, soft studio lighting. Keep the exact art style of "
    "the reference images: Western-influenced anime comic art, cel shading with soft highlights, bold clean black "
    "outlines, vivid colour. Her whole body from the top of her hair to the soles of her flip-flops is in frame with a "
    "small margin. Fully clothed, non-explicit character design reference. "
)

REFS = {
    "front": (["r2_body_bike.png", "r1_face.png", "r3_upper.png", "r4_abs.png", "r6_feet.png"],
              "image 1 shows her full body and outfit, image 2 her face, image 3 her upper body, outfit and eyes, "
              "image 4 her abs, gloves and navel piercing, image 5 her flip-flops"),
}

VIEW = {
    "front": "Character turnaround sheet, single full-body FRONT view. Draw the same woman as in the reference images ({refs}). "
             "She stands straight and faces the viewer directly, relaxed neutral pose, arms hanging slightly away from "
             "her sides, feet about shoulder-width apart, calm neutral expression with her mouth closed and the small "
             "fang showing. ",
    "side_left": "Character turnaround sheet, single full-body SIDE view in exact profile: she faces the LEFT edge of "
                 "the image, so we see her right side. Draw the same woman as in the reference images ({refs}); image 1 "
                 "is her front view, keep everything identical to it, only turn her 90 degrees. Same neutral standing "
                 "pose, arms relaxed at her sides, same scale and framing as image 1. Her hair falls down her back, the "
                 "backpack is seen from the side, the band-aid on her right knee faces the viewer. ",
    "side_right": "Character turnaround sheet, single full-body SIDE view in exact profile: she faces the RIGHT edge of "
                  "the image, so we see her left side. Draw the same woman as in the reference images ({refs}); image 1 "
                  "is her front view, keep everything identical to it, only turn her 90 degrees. Same neutral standing "
                  "pose, arms relaxed at her sides, same scale and framing as image 1. Her hair falls down her back, the "
                  "backpack is seen from the side, the shirt logo is on the side facing the viewer. ",
    "back": "Character turnaround sheet, single full-body BACK view: she faces directly away from the viewer, we see "
            "only her back. Draw the same woman as in the reference images ({refs}); image 1 is her front view, keep "
            "everything identical to it, only turn her around 180 degrees. Same neutral standing pose, arms relaxed at "
            "her sides, same scale and framing as image 1. We see her long blonde hair falling over the dark-red "
            "backpack, the back of the red visor band, the back of her cropped tee, the denim shorts from behind with "
            "the paler tan lines and freckles along the hem on the backs of her upper thighs, and the heels of her "
            "flip-flops. ",
}


def b64(path, maxside=1536):
    im = Image.open(path).convert("RGB")
    if max(im.size) > maxside:
        im.thumbnail((maxside, maxside), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "PNG")
    return base64.b64encode(buf.getvalue()).decode()


def call(model, images, prompt, ratio, res):
    c = SPEC[model]
    body = {"modelId": model, "images": images[: c.get("maxInputImages") or 3],
            "prompt": prompt[: c.get("promptCharacterLimit", 1500)], "safe_mode": False, "output_format": "png"}
    if ratio and ratio in c.get("aspectRatios", [ratio]):
        body["aspect_ratio"] = ratio
    if res and c.get("resolutions"):
        body["resolution"] = res if res in c["resolutions"] else c["resolutions"][-1]
    if c.get("qualities"):
        body["quality"] = c["qualities"][-1]
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers=HDR, method="POST")
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            data, ctype = r.read(), r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}: {e.read().decode(errors='replace')[:400]}", time.time() - t0, len(body["images"])
    if ctype.startswith("image/"):
        return data, None, time.time() - t0, len(body["images"])
    try:
        j = json.loads(data)
        img = (j.get("images") or [None])[0]
        return (base64.b64decode(img) if img else None), (None if img else str(j)[:400]), time.time() - t0, len(body["images"])
    except Exception as e:
        return None, f"{ctype}: {data[:200]!r} {e}", time.time() - t0, len(body["images"])


def main():
    args = sys.argv[1:]
    opts = {}
    for k in ("--refs", "--ratio", "--res", "--tag"):
        if k in args:
            i = args.index(k); opts[k] = args[i + 1]; del args[i:i + 2]
    view, jobs = args[0], args[1:]
    if "--refs" in opts:
        paths = opts["--refs"].split(",")
        names = ", ".join(f"image {i + 1}" for i in range(len(paths)))
        refs_text = opts.get("--tag-refs", names)
    else:
        files, refs_text = REFS[view]
        paths = [os.path.join(HERE, "refs", f) for f in files]
    if view != "front" and "--refs" in opts:
        refs_text = ("image 1 is her finished front view; the other images show her face, outfit and details "
                     "up close")
    prompt = VIEW[view].format(refs=refs_text) + COMMON + DESC
    images = [b64(p) for p in paths]
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    work = []
    for j in jobs:
        m, _, n = j.partition(":")
        for k in range(int(n or 1)):
            work.append((m, k))

    def run(mk):
        m, k = mk
        tag = opts.get("--tag", "")
        out = os.path.join(HERE, "out", f"{view}{tag}__{m}__{k}.png")
        while os.path.exists(out):
            k += 10; out = os.path.join(HERE, "out", f"{view}{tag}__{m}__{k}.png")
        data, err, dt, nimg = call(m, images, prompt, opts.get("--ratio", "2:3"), opts.get("--res", "2K"))
        if data:
            open(out, "wb").write(data)
        rec = {"view": view, "model": m, "out": out if data else None, "err": err, "secs": round(dt, 1),
               "inputs": nimg, "time": time.strftime("%H:%M:%S")}
        with open(os.path.join(HERE, "out", "log.jsonl"), "a") as f:
            f.write(json.dumps(rec) + "\n")
        return rec

    with cf.ThreadPoolExecutor(8) as ex:
        for rec in ex.map(run, work):
            print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    main()
