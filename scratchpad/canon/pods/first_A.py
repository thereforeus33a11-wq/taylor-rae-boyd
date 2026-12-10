"""Pod A first-image check: the anime painting model loads and draws one plain still life (no character).
Writes /root/art/smoke/first_A.png and prints seconds for load and for the image."""
import time, torch
from diffusers import StableDiffusionXLPipeline
t0 = time.time()
pipe = StableDiffusionXLPipeline.from_pretrained('/root/art/models/wai15', torch_dtype=torch.float16).to('cuda')
t1 = time.time()
img = pipe('a white teapot on a wooden table, still life, anime illustration', negative_prompt='lowres, blurry, text',
           num_inference_steps=28, guidance_scale=5.5, width=1024, height=1024,
           generator=torch.Generator('cuda').manual_seed(1)).images[0]
t2 = time.time()
img.save('/root/art/smoke/first_A.png')
print(f'FIRST_A load {t1 - t0:.1f}s image {t2 - t1:.1f}s size {img.size}')
