#!/bin/bash
# Pod B per-boot step: Blender's system libraries live on the container disk, so they are reinstalled after a stop.
echo "boot B $(date -u +%FT%TZ)"
apt-get -qq update >/dev/null 2>&1; DEBIAN_FRONTEND=noninteractive apt-get -qq install -y libxrender1 libxi6 libxkbcommon0 \
  libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxrandr2 libxinerama1 libxcursor1 >/dev/null 2>&1 && echo "blender libs ok"
