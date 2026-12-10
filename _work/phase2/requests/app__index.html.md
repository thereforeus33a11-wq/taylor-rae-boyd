# Request for app/index.html (Phase 2)

From: the Phase 2 Android build. Owner now: hands slice 1. Apply with `app__js__main.js.md` 2.

Right after the `#swHands` row (line 193 at the time of writing):

```html
<div class="sw"><span class="name">Real screen</span><span class="why" id="swRealScreenWhy"></span><button type="button" role="switch" class="toggle" id="swRealScreen" aria-label="His hands on your real screen"></button></div>
<div id="hisApps" class="sub"></div>
```

Test: the e2e settings test finds `#swRealScreen` after `#swHands` and `#hisApps` after it.
