'use strict';

const COMMON_FRACTIONS = [
  { decimal: 1 / 8, label: '1/8' },
  { decimal: 1 / 4, label: '1/4' },
  { decimal: 1 / 3, label: '1/3' },
  { decimal: 3 / 8, label: '3/8' },
  { decimal: 1 / 2, label: '1/2' },
  { decimal: 5 / 8, label: '5/8' },
  { decimal: 2 / 3, label: '2/3' },
  { decimal: 3 / 4, label: '3/4' },
  { decimal: 7 / 8, label: '7/8' },
];

const FRACTION_TOLERANCE = 0.01;

function assertFiniteNumber(value, name) {
  if (typeof value !== 'number' || !Number.isFinite(value)) {
    throw new RangeError(`${name} must be a finite number`);
  }
}

/**
 * Scales a single ingredient amount from baseServings to targetServings.
 *
 * @param {number} baseAmount
 * @param {number} baseServings
 * @param {number} targetServings
 * @returns {number}
 */
function scaleAmount(baseAmount, baseServings, targetServings) {
  assertFiniteNumber(baseAmount, 'baseAmount');
  assertFiniteNumber(baseServings, 'baseServings');
  assertFiniteNumber(targetServings, 'targetServings');

  if (baseAmount < 0) {
    throw new RangeError('baseAmount must be zero or positive');
  }
  if (baseServings <= 0) {
    throw new RangeError('baseServings must be greater than zero');
  }
  if (targetServings <= 0) {
    throw new RangeError('targetServings must be greater than zero');
  }

  const scaled = (baseAmount * targetServings) / baseServings;
  const normalized = Number(scaled.toPrecision(12));
  return normalized === 0 ? 0 : normalized;
}

/**
 * Formats a numeric quantity into a readable kitchen measurement string,
 * using common fractions when close and clean decimals otherwise.
 *
 * @param {number} value
 * @returns {string}
 */
function formatAmount(value) {
  assertFiniteNumber(value, 'value');

  if (value < 0) {
    throw new RangeError('value must be zero or positive');
  }
  if (value === 0) {
    return '0';
  }

  const whole = Math.floor(value);
  const fraction = value - whole;

  if (whole > 0 && fraction < FRACTION_TOLERANCE) {
    return String(whole);
  }

  if (1 - fraction < FRACTION_TOLERANCE) {
    return String(whole + 1);
  }

  let bestMatch = null;
  let smallestDiff = FRACTION_TOLERANCE;

  for (const candidate of COMMON_FRACTIONS) {
    const diff = Math.abs(fraction - candidate.decimal);
    if (diff <= smallestDiff) {
      smallestDiff = diff;
      bestMatch = candidate;
    }
  }

  if (bestMatch) {
    return whole > 0 ? `${whole} ${bestMatch.label}` : bestMatch.label;
  }

  const rounded = Math.round(value * 100) / 100;
  if (rounded === 0) {
    return String(Number(value.toPrecision(2)));
  }
  return String(rounded);
}

/**
 * Chooses the singular or plural unit label for a cooking quantity.
 * Quantities between 0 and 1 (inclusive) use singular (e.g. "1/2 cup", "1 egg").
 *
 * @param {number} amount
 * @param {string} [singular]
 * @param {string} [plural]
 * @returns {string}
 */
function formatUnit(amount, singular = '', plural = '') {
  assertFiniteNumber(amount, 'amount');

  if (!singular) {
    return '';
  }
  if (!plural) {
    return singular;
  }

  return amount > 0 && amount <= 1 + 1e-9 ? singular : plural;
}

/**
 * Scales an entire recipe without mutating the original recipe object.
 *
 * @param {object} recipe
 * @param {number} targetServings
 * @returns {object}
 */
function scaleRecipe(recipe, targetServings) {
  if (!recipe || typeof recipe !== 'object') {
    throw new TypeError('recipe must be an object');
  }
  if (!Array.isArray(recipe.ingredients)) {
    throw new TypeError('recipe.ingredients must be an array');
  }

  const scaleFactor = scaleAmount(1, recipe.baseServings, targetServings);

  const ingredients = recipe.ingredients.map((item) => {
    if (item.amount === null || item.amount === undefined) {
      return {
        ...item,
        scaledAmount: null,
        formattedAmount: '',
        displayUnit: item.unit || '',
        displayName: item.name,
      };
    }

    const scaledAmount = scaleAmount(item.amount, recipe.baseServings, targetServings);
    return {
      ...item,
      scaledAmount,
      formattedAmount: formatAmount(scaledAmount),
      displayUnit: formatUnit(scaledAmount, item.unit, item.unitPlural),
      displayName: item.namePlural
        ? formatUnit(scaledAmount, item.name, item.namePlural)
        : item.name,
    };
  });

  let scaledYield = null;
  if (recipe.baseYield && typeof recipe.baseYield.amount === 'number') {
    const yieldAmount = scaleAmount(
      recipe.baseYield.amount,
      recipe.baseServings,
      targetServings
    );
    scaledYield = {
      ...recipe.baseYield,
      scaledAmount: yieldAmount,
      formattedAmount: formatAmount(yieldAmount),
      displayUnit: formatUnit(
        yieldAmount,
        recipe.baseYield.unit,
        recipe.baseYield.unitPlural
      ),
    };
  }

  return {
    ...recipe,
    servings: targetServings,
    scaleFactor,
    yield: scaledYield,
    ingredients,
  };
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = {
    scaleAmount,
    formatAmount,
    formatUnit,
    scaleRecipe,
  };
} else {
  globalThis.RecipeScaler = {
    scaleAmount,
    formatAmount,
    formatUnit,
    scaleRecipe,
  };
}
