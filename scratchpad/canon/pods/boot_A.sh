#!/bin/bash
# Pod A per-boot step (the container disk is fresh after each stop; /root/art persists). Nothing to reinstall:
# the venv on /root/art uses the image's own python and torch.
echo "boot A $(date -u +%FT%TZ)"; nvidia-smi --query-gpu=name --format=csv,noheader
