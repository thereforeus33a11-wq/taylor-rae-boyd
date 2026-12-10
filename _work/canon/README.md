# Work branch: canon pass rig tools (W0)

This branch is only for the canon pass's code-only rig tools (CANON_PLAN §6.2 W0, A7). It is never merged into main, and it gets deleted once the tools are copied out.

- docs/: the plan (CANON_PLAN, STUDY, TOOLS), the articulation spec (ARTICULATION_SPEC: §4 is the art work order, §4.9–4.10 cover the rig file and its checks, §2.14 the skeleton, §3 the governor) and OUTFIT_SPEC (garment layering).
- body2d_tools/: the old 2D body's cut, unmix, recomposite and atlas tools (split.py, proof2.py, atlas.py, ulib.py and the rest), to port to the new frame and to rig2 pieces. Read them as code. They refer to art files that aren't here, on purpose.
- rig2_core/: a snapshot of the rig2 core build (R0, the limits table and governor). R1 to R4 are still being built elsewhere.

No images of him are in this branch, and none may be added. Tests use synthetic shapes only. No keys.
