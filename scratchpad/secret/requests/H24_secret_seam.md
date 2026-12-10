# Request for H24 (serve.py server integration): leave one seam for his secrets

From: the secret design (scratchpad/secret/SECRET_SPEC.md §4, §5.4, §9). File: serve.py, `Handler._proxy` / `_stream`
(serve.py:4409-4604). Nothing to build for the secret now; SEC1 lands after H29 and hooks in here.
**For the lead:** copy this file into `hands_build/requests/` before H24 (wave 3) starts, or the seam won't be kept.

Please keep these shapes so SEC1 can wrap them:

- Put the meter lane and the image-part refusal **before** the body rebuild (serve.py:4474-4479), and keep the rebuild
  in one place, so one more step (the secret block, streamed calls only) can sit after every gate and before
  `Request(...)` (serve.py:4488).
- The upstream non-2xx body is passed through in **two** places today: `_proxy`'s `HTTPError` branch
  (serve.py:4497-4499) and `_stream`'s (serve.py:4551-4557). A shared helper for both is welcome; if they stay two,
  keep each a few lines with no other logic in between, so SEC1 can replace the body on calls that carried his secrets.
  The same for the two `502` answers (serve.py:4501, 4561), which SEC1 cuts to the exception type name on those calls.
- In `_stream`, keep `meter.feed` then `kid.feed` (serve.py:4578-4579) as the first readers of each raw chunk and the
  write to the page right after them, so a rewrite step can sit between `kid.feed` and the write.
- Keep the non-streamed path's order: `_settle` and the reply kid check read the raw answer before it is written
  (serve.py:4502-4516), so SEC1 can rebuild the answer after them.
- Never log, broadcast or hand off `req_obj` or a reply's text (as today).
