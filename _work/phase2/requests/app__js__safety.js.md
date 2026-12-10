# Request for app/js/safety.js (Phase 2)

From: the Phase 2 Android build. Owner now: hands slice 1. Apply with `app__serve.py.md` 3 and 5.

## 1. The two new Safety items (switches the owner flips in his page)

| key | label | default | exists | hint |
|---|---|---|---|---|
| `apps` | App allowlist | on (missing reads on) | true (moves out of reserved, in place, as `addons` did) | `his hands use only the apps you tick; the long press keeps only their screens` |
| `settingsLook` | Settings and home screen look-only | on (missing reads on) | true, new, after `apps` | `he can look at Settings and your home screen, never change them` |

- `SAFETY_KEYS` gains `'apps'` and `'settingsLook'`, in the same order as serve.py's `SAFETY_ITEMS`.
- Turning either off is a loosening (paired page only), as with every item.

## 2. Android's own grants, shown read-only (review S25)

These are switched in Android's Settings, not in his page. His page shows them so the owner sees the whole picture in
one place. They come from `POST /api/native/grants` (`app__serve.py.md` 5), as `native.grants` in the boot or status
body. They aren't Safety items and aren't stored in the house. They have no toggle: each row has a **Change in
Android** line naming the Settings page.

| key | label | default (no report yet) | hint | where it's changed |
|---|---|---|---|---|
| `role` | Long press calls him up | off | `Android's "Digital assistant app" is Taylor` | Settings, Apps, Default apps, Digital assistant app |
| `hands` | Taylor's hands (accessibility) | off | `Android lets his hands see and use the apps you tick` | Settings, Accessibility, Taylor's hands |
| `keyboard` | Taylor's keyboard | off | `his keyboard is enabled; it's switched in only while he drives` | Settings, Keyboard |
| `screenText` | Screen text on a call-up | off | `"Use text from screen" was on at the last call-up` | The Digital assistant app page |
| `screenshot` | Screenshot on a call-up | off | `"Use screenshot" was on at the last call-up; pictures wait for E1` | The Digital assistant app page |

- `screenText` and `screenshot` are what arrived on the last call-up (Android doesn't expose the toggles themselves).
- Missing or unpaired: every row reads off, with `pair his app to see this`.

## 3. Tests

- The js/py list comparison passes with `apps` and `settingsLook`.
- `safety.apps: 'off'` reads off; missing reads on; the master off suspends both.
- The five grant rows render read-only from a `native.grants` fixture and read off without it.
- None of the five rows changes any house value.
