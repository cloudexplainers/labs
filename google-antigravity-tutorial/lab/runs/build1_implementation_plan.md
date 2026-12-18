# Pancake Recipe Scaler — Implementation Plan

Build a zero-dependency recipe scaler web page in `/Users/Shared/ag-tutorial-lab/recipe-scaler` using plain HTML, CSS, and JavaScript. The page displays a 2-serving classic pancake recipe whose ingredient amounts and pancake yield update live whenever the serving count changes, backed by a pure math module (`scale.js`) verified with Node's built-in test runner (`node --test`).

## Project Structure

All files will live directly in the workspace root (no frameworks, no `package.json`, no third-party dependencies):

- `index.html` — Semantic HTML5 page with recipe header, servings controls, ingredient list, and step-by-step instructions.
- `styles.css` — Clean, responsive editorial styling with kitchen-friendly typography, tabular numerals for aligned quantities, and accessible focus/hover states.
- `scale.js` — Pure, DOM-free scaling and measurement-formatting logic.
- `app.js` — Pancake recipe data (2 servings base) and DOM rendering/event wiring.
- `scale.test.js` — Unit tests using `node:test` and `node:assert/strict`.

## Architecture & Key Decisions

### 1. Module Loading (`file://` + Node Compatibility)
Browsers block `<script type="module">` when opening `index.html` directly from disk via `file://` due to CORS restrictions. To guarantee the page works both by double-clicking `index.html` *and* over a local HTTP server—while remaining directly importable in `node --test` with no `package.json`—`scale.js` will use a minimal dual-environment export at the bottom of the file:

```js
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { scaleAmount, formatAmount, formatUnit, scaleRecipe };
} else {
  globalThis.RecipeScaler = { scaleAmount, formatAmount, formatUnit, scaleRecipe };
}
```

> [!NOTE]
> If you prefer native ES modules (`export`/`import` with `<script type="module">`) and plan to always serve the page over HTTP, let me know before proceeding and I can use ESM instead.

### 2. Scaling & Formatting Logic (`scale.js`)
Pure functions with no side effects or DOM references:
- **`scaleAmount(baseAmount, baseServings, targetServings)`**
  - Validates that `baseServings > 0`, `targetServings > 0`, and `baseAmount >= 0` are finite numbers (throws `RangeError` otherwise).
  - Computes `(baseAmount * targetServings) / baseServings` and normalizes floating-point noise (e.g., `0.30000000000000004` → `0.3`).
- **`formatAmount(value)`**
  - Converts scaled numeric values into clean kitchen-friendly strings:
    - Whole numbers: `2` → `"2"`
    - Common fractions & mixed numbers (within tight tolerance): `0.125` → `"1/8"`, `0.25` → `"1/4"`, `0.333...` → `"1/3"`, `0.5` → `"1/2"`, `0.666...` → `"2/3"`, `0.75` → `"3/4"`, `1.5` → `"1 1/2"`, etc.
    - Clean decimal fallback (up to 2 decimal places, trailing zeros stripped) for values not near a standard kitchen fraction (e.g., `1.2`, `0.35`).
- **`formatUnit(amount, singular, plural)`**
  - Picks singular vs. plural unit labels accurately (e.g., `1 egg` vs. `2 eggs`, `1/2 cup` vs. `1 1/2 cups`, abbreviations like `tbsp` / `tsp` stay unchanged).
- **`scaleRecipe(recipe, targetServings)`**
  - Returns a new scaled recipe object without mutating the input, scaling every ingredient's amount (preserving non-numeric/optional items like `"to taste"` if present) as well as total pancake yield.

### 3. Default Recipe (2 Servings) & Interactive UI (`index.html`, `styles.css`, `app.js`)
**Classic Fluffy Pancakes (Base: 2 servings / 6 pancakes):**
- `1` cup all-purpose flour
- `1` tbsp granulated sugar
- `1 1/2` tsp baking powder
- `1/4` tsp fine salt
- `3/4` cup milk
- `1` large egg
- `2` tbsp unsalted butter, melted
- `1/2` tsp vanilla extract

**UI & Interactions:**
- **Servings controls**: Accessible `<input type="number">` (`min="1"`, `max="100"`, `step="1"`), `−` / `+` stepper buttons, quick-select buttons (`1`, `2`, `4`, `6`, `8`), and a subtle reset button when servings differ from `2`.
- **Live updates**: Changing the servings immediately recalculates and updates every ingredient amount, unit pluralization, and total pancake yield, with `aria-live="polite"` feedback for assistive technologies.
- **Input resilience**: Gracefully handles temporary empty or out-of-range typing (shows a clear validation hint without breaking displayed amounts or producing `NaN`).
- **Styling**: Warm, readable recipe card layout (`prefers-color-scheme` support or clean light paper palette with crisp contrast), `font-variant-numeric: tabular-nums` so quantities align neatly, and mobile-friendly touch targets.

### 4. Automated Tests (`scale.test.js`)
Tested with Node's built-in test runner (`node --test`, Node `v26.14.0` detected):
- Proportional scaling up (`2 → 4`, `2 → 6`), down (`2 → 1`), and odd ratios (`2 → 3`, `2 → 5`).
- Floating-point precision edge cases (no `0.30000000000000004` artifacts).
- Kitchen fraction and mixed-number formatting (`1/8`, `1/4`, `1/3`, `1/2`, `2/3`, `3/4`, `1 1/2`, whole numbers, decimal fallback, `0`).
- Unit singular/plural formatting.
- Full `scaleRecipe` immutability, yield scaling, and handling of optional/unmeasured items.
- Validation errors (`RangeError`) for zero, negative, `NaN`, and non-finite inputs.

## Verification Plan
1. Run `node --test` in `/Users/Shared/ag-tutorial-lab/recipe-scaler` and verify all tests pass with exit code `0`.
2. Open `index.html` in a browser and verify:
   - Initial render shows the pancake recipe at 2 servings with all base amounts and yield (`6 pancakes`).
   - Changing servings via input typing, `−`/`+` buttons, and quick presets updates every amount and yield accurately.
   - Invalid/empty input is handled cleanly without `NaN` appearing in the UI.
