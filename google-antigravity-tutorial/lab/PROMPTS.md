# Every prompt typed into Google Antigravity 2.41.3, in order

Each one went into the message box of the desktop app, with the permission preset set to Request Review in that conversation's own picker. `make_lab.sh` makes the empty project first.

1. The first build (a new project on the empty folder; permission preset Request Review)

```text
/plan Build a recipe scaler web page in this empty folder. Plain HTML, CSS and JavaScript, no frameworks or packages. Show a pancake recipe for 2 servings, and when I change the servings, every amount updates. Put the math in scale.js and test it with Node's built-in test runner.
```

   Then, instead of clicking Proceed on the plan:

```text
Looks good. Proceed, but leave out the quick-select buttons: just the number box with the minus and plus buttons.
```

2. A new conversation, no AGENTS.md in the project yet

```text
When servings go above 8, show a tip under the ingredients: "Big batch: use two pans." Then check it in the browser.
```

3. After discarding run 2's uncommitted changes and committing lab/files/AGENTS.md as AGENTS.md: a new conversation, the same request

```text
When servings go above 8, show a tip under the ingredients: "Big batch: use two pans." Then check it in the browser.
```

4. After committing lab/files/skills/ship-check/SKILL.md to .agents/skills/ship-check/: a new conversation

```text
Is the app ready to ship?
```

5. After `make_lab.sh pantry` (adds .agents/mcp_config.json and tools/): a new conversation

```text
Use the pantry tool to see what's in my kitchen. Which pancake ingredients am I missing for 6 servings?
```

6. A new conversation

```text
Check the page in two browser subagents at the same time: one at phone width (390 px wide), one at desktop width (1280 px wide). Report any layout problems. Don't change any files.
```
