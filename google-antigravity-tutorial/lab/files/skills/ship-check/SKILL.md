---
name: ship-check
description: Gets the recipe scaler ready to ship. Use when the user asks to ship, release, or check that the app is ready. Don't use for small edits.
---

# Ship check

1. Run `node --test`. If any test fails, stop and report it.
2. Serve this folder with `python3 -m http.server 8123` and check the page in the browser at 2 servings and at 6 servings.
3. Add a section to RELEASE_NOTES.md: today's date, then three short bullets on what changed.
4. Reply with a three-row table (Tests, Browser, Release notes), each marked ✅ or ❌.
