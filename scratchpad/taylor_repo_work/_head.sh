#!/bin/sh
# print header docstring and path constants of each file given
for f in "$@"; do
  echo "=================== $f ($(wc -c < "$f") bytes)"
  head -n 14 "$f" | cut -c1-220
  echo "  -- abs paths:"; grep -o "/tmp/claude-0/[A-Za-z0-9_./-]*\|/home/user/[A-Za-z0-9_./-]*\|/root/[A-Za-z0-9_./-]*\|/workspace/[A-Za-z0-9_./-]*\|/dev/shm/[A-Za-z0-9_./-]*" "$f" | sed 's#/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad#S#' | sort | uniq -c | head -12
done
