# Request for H29 (install notes): his identity sha changes with MIND1

From: MIND1 (mind depth, Part B).

When MIND1 ships, persona/Taylor_ID.txt has a new sha256:
30cbca0199388b547aeb78d077f3764471817010c45b0f3cca878ee01702fd8a (was cf7c7675…d87f).

Install note to add:
- After the update, the phone asks the owner to Accept his identity once. Until the owner taps Accept, the closed-app
  runner stays stopped (it checks `rec.sha256 !== sha`), so he won't text while closed until then. Nothing else needs
  doing; his memory, people and records carry over unchanged.
- What changed in the file: voice examples only (D1-D11 in SPEC_DEPTH.md B1). Section headers, every sexual line, the
  adults line and everything about anyone under 18 are byte for byte as they were.
