'use strict';

(function initRecipeScaler() {
  const { scaleRecipe, formatAmount } = globalThis.RecipeScaler;

  const MIN_SERVINGS = 1;
  const MAX_SERVINGS = 100;

  const PANCAKE_RECIPE = {
    title: 'Classic Fluffy Pancakes',
    baseServings: 2,
    baseYield: {
      amount: 6,
      unit: 'pancake',
      unitPlural: 'pancakes',
    },
    ingredients: [
      {
        id: 'flour',
        amount: 1,
        unit: 'cup',
        unitPlural: 'cups',
        name: 'all-purpose flour',
      },
      {
        id: 'sugar',
        amount: 1,
        unit: 'tbsp',
        name: 'granulated sugar',
      },
      {
        id: 'baking-powder',
        amount: 1.5,
        unit: 'tsp',
        name: 'baking powder',
      },
      {
        id: 'salt',
        amount: 0.25,
        unit: 'tsp',
        name: 'fine salt',
      },
      {
        id: 'milk',
        amount: 0.75,
        unit: 'cup',
        unitPlural: 'cups',
        name: 'milk',
      },
      {
        id: 'egg',
        amount: 1,
        unit: '',
        name: 'large egg',
        namePlural: 'large eggs',
      },
      {
        id: 'butter',
        amount: 2,
        unit: 'tbsp',
        name: 'unsalted butter',
        note: 'melted, plus extra for the skillet',
      },
      {
        id: 'vanilla',
        amount: 0.5,
        unit: 'tsp',
        name: 'vanilla extract',
      },
    ],
  };

  const servingsInput = document.getElementById('servings-input');
  const decreaseBtn = document.getElementById('decrease-servings');
  const increaseBtn = document.getElementById('increase-servings');
  const yieldEl = document.getElementById('recipe-yield');
  const scaleBadgeEl = document.getElementById('scale-badge');
  const feedbackEl = document.getElementById('servings-feedback');
  const ingredientsListEl = document.getElementById('ingredients-list');
  const inlineIngredientEls = document.querySelectorAll('[data-ingredient]');
  const inlineYieldEls = document.querySelectorAll('[data-yield]');

  let currentServings = PANCAKE_RECIPE.baseServings;

  function formatQuantityLabel(ingredient) {
    if (!ingredient.formattedAmount) {
      return '';
    }
    return ingredient.displayUnit
      ? `${ingredient.formattedAmount} ${ingredient.displayUnit}`
      : ingredient.formattedAmount;
  }

  function formatInlineIngredient(ingredient) {
    if (ingredient.displayUnit) {
      return `${ingredient.formattedAmount} ${ingredient.displayUnit}`;
    }
    return `${ingredient.formattedAmount} ${ingredient.displayName}`;
  }

  function render(servings) {
    const scaled = scaleRecipe(PANCAKE_RECIPE, servings);

    // Update yield display
    const yieldText = `${scaled.yield.formattedAmount} ${scaled.yield.displayUnit}`;
    yieldEl.textContent = yieldText;
    for (const el of inlineYieldEls) {
      el.textContent = yieldText;
    }

    // Update scale badge
    if (servings === PANCAKE_RECIPE.baseServings) {
      scaleBadgeEl.textContent = `Base recipe (${servings} servings)`;
    } else {
      const factorLabel = formatAmount(scaled.scaleFactor);
      const servingWord = servings === 1 ? 'serving' : 'servings';
      scaleBadgeEl.textContent = `${factorLabel}× base (${servings} ${servingWord})`;
    }

    // Update stepper disabled states
    decreaseBtn.disabled = servings <= MIN_SERVINGS;
    increaseBtn.disabled = servings >= MAX_SERVINGS;

    // Render ingredients list
    const fragment = document.createDocumentFragment();
    const byId = new Map();

    for (const ingredient of scaled.ingredients) {
      byId.set(ingredient.id, ingredient);

      const li = document.createElement('li');
      li.className = 'ingredient-item';

      const qtySpan = document.createElement('span');
      qtySpan.className = 'ingredient-qty';
      qtySpan.textContent = formatQuantityLabel(ingredient);

      const nameSpan = document.createElement('span');
      nameSpan.className = 'ingredient-name';
      nameSpan.textContent = ingredient.displayName;

      if (ingredient.note) {
        const noteSpan = document.createElement('span');
        noteSpan.className = 'ingredient-note';
        noteSpan.textContent = `, ${ingredient.note}`;
        nameSpan.appendChild(noteSpan);
      }

      li.append(qtySpan, nameSpan);
      fragment.appendChild(li);
    }

    ingredientsListEl.replaceChildren(fragment);

    // Update inline amounts inside directions
    for (const el of inlineIngredientEls) {
      const ingredient = byId.get(el.dataset.ingredient);
      if (ingredient) {
        el.textContent = formatInlineIngredient(ingredient);
      }
    }
  }

  function applyServings(nextServings, syncInput) {
    currentServings = nextServings;
    if (syncInput) {
      servingsInput.value = String(nextServings);
    }
    feedbackEl.textContent = '';
    render(currentServings);
  }

  function handleInput() {
    const raw = servingsInput.value.trim();
    if (raw === '') {
      feedbackEl.textContent = `Enter a number from ${MIN_SERVINGS} to ${MAX_SERVINGS}.`;
      return;
    }

    const parsed = Number(raw);
    if (!Number.isFinite(parsed) || parsed < MIN_SERVINGS || parsed > MAX_SERVINGS) {
      feedbackEl.textContent = `Please choose between ${MIN_SERVINGS} and ${MAX_SERVINGS} servings.`;
      return;
    }

    applyServings(parsed, false);
  }

  function handleBlur() {
    const raw = servingsInput.value.trim();
    const parsed = Number(raw);
    if (raw === '' || !Number.isFinite(parsed)) {
      servingsInput.value = String(currentServings);
      feedbackEl.textContent = '';
      return;
    }

    const clamped = Math.min(MAX_SERVINGS, Math.max(MIN_SERVINGS, parsed));
    applyServings(clamped, true);
  }

  decreaseBtn.addEventListener('click', () => {
    const next = Math.max(MIN_SERVINGS, Math.ceil(currentServings) - 1);
    applyServings(next, true);
  });

  increaseBtn.addEventListener('click', () => {
    const next = Math.min(MAX_SERVINGS, Math.floor(currentServings) + 1);
    applyServings(next, true);
  });

  servingsInput.addEventListener('input', handleInput);
  servingsInput.addEventListener('blur', handleBlur);

  // Initial render at 2 servings
  render(currentServings);
})();
