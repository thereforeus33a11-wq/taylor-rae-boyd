#!/bin/sh
# Pack the bake-off for download: per-line audition wavs and mined draws at 16 kHz 16-bit mono (sox), xz.
set -e
cd /workspace/taylor/accent
rm -rf pack && mkdir -p pack/b/aud16 pack/b/aud pack/m/mine16
ls aud/*_l[0-9].wav | xargs -P 32 -I{} sh -c 'f={}; sox "$f" -r 16000 -b 16 -c 1 pack/b/aud16/$(basename "$f")'
cp aud/meta*.json pack/b/aud/
for d in qwen maya moss vox; do
  mkdir -p pack/m/mine/$d pack/m/mine16/$d
  cp mine/$d/*.json pack/m/mine/$d/
  ls mine/$d/*.wav | xargs -P 32 -I{} sh -c 'f={}; sox "$f" -r 16000 -b 16 -c 1 pack/m/mine16/'$d'/$(basename "$f")'
done
cp lines.json *.py *.sh pack/b/
cd pack/b && tar -cf - . | xz -T0 -6 > ../bake.txz && cd ../m && tar -cf - . | xz -T0 -6 > ../mine.txz && cd ..
for f in bake.txz mine.txz; do sha256sum $f > $f.sha256; done
ls -la; echo PACK-DONE
