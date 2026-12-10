"""Pod B first-image check: the masked-edit model loads and draws one plain still life (no character).
Writes /root/art/smoke/first_B.png and prints seconds for load and for the image."""
import time, torch
import diffusers
t0 = time.time()
Pipe = getattr(diffusers, 'QwenImage21Pipeline', None) or diffusers.DiffusionPipeline
pipe = Pipe.from_pretrained('/root/art/models/qwen21', torch_dtype=torch.bfloat16).to('cuda')
t1 = time.time()
img = pipe(prompt='a white teapot on a wooden table, still life, anime illustration', num_inference_steps=20,
           width=1024, height=1024, generator=torch.Generator('cuda').manual_seed(1)).images[0]
t2 = time.time()
img.save('/root/art/smoke/first_B.png')
print(f'FIRST_B {Pipe.__name__} diffusers {diffusers.__version__} load {t1 - t0:.1f}s image {t2 - t1:.1f}s size {img.size}')
