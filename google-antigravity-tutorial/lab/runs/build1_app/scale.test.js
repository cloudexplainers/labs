'use strict';

const { describe, it } = require('node:test');
const assert = require('node:assert/strict');
const {
  scaleAmount,
  formatAmount,
  formatUnit,
  scaleRecipe,
} = require('./scale.js');

describe('scaleAmount', () => {
  it('returns the original amount when servings are unchanged', () => {
    assert.equal(scaleAmount(1.5, 2, 2), 1.5);
    assert.equal(scaleAmount(0.75, 2, 2), 0.75);
  });

  it('scales up cleanly for whole multiples', () => {
    assert.equal(scaleAmount(1, 2, 4), 2);
    assert.equal(scaleAmount(0.75, 2, 6), 2.25);
    assert.equal(scaleAmount(1.5, 2, 4), 3);
  });

  it('scales down cleanly', () => {
    assert.equal(scaleAmount(1, 2, 1), 0.5);
    assert.equal(scaleAmount(0.25, 2, 1), 0.125);
    assert.equal(scaleAmount(2, 2, 1), 1);
  });

  it('handles odd ratios and avoids floating-point noise', () => {
    assert.equal(scaleAmount(0.2, 2, 3), 0.3);
    assert.equal(scaleAmount(0.75, 2, 3), 1.125);
    assert.equal(scaleAmount(1, 2, 5), 2.5);
  });

  it('allows zero ingredient amount', () => {
    assert.equal(scaleAmount(0, 2, 6), 0);
  });

  it('throws RangeError for invalid inputs', () => {
    assert.throws(() => scaleAmount(-1, 2, 4), RangeError);
    assert.throws(() => scaleAmount(1, 0, 4), RangeError);
    assert.throws(() => scaleAmount(1, -2, 4), RangeError);
    assert.throws(() => scaleAmount(1, 2, 0), RangeError);
    assert.throws(() => scaleAmount(1, 2, -3), RangeError);
    assert.throws(() => scaleAmount(NaN, 2, 4), RangeError);
    assert.throws(() => scaleAmount(1, 2, Infinity), RangeError);
  });
});

describe('formatAmount', () => {
  it('formats zero and whole numbers', () => {
    assert.equal(formatAmount(0), '0');
    assert.equal(formatAmount(1), '1');
    assert.equal(formatAmount(12), '12');
  });

  it('formats common kitchen fractions', () => {
    assert.equal(formatAmount(0.125), '1/8');
    assert.equal(formatAmount(0.25), '1/4');
    assert.equal(formatAmount(1 / 3), '1/3');
    assert.equal(formatAmount(0.375), '3/8');
    assert.equal(formatAmount(0.5), '1/2');
    assert.equal(formatAmount(0.625), '5/8');
    assert.equal(formatAmount(2 / 3), '2/3');
    assert.equal(formatAmount(0.75), '3/4');
    assert.equal(formatAmount(0.875), '7/8');
  });

  it('formats mixed numbers', () => {
    assert.equal(formatAmount(1.5), '1 1/2');
    assert.equal(formatAmount(2.25), '2 1/4');
    assert.equal(formatAmount(1 + 1 / 3), '1 1/3');
    assert.equal(formatAmount(3.875), '3 7/8');
  });

  it('rounds values very close to whole numbers', () => {
    assert.equal(formatAmount(0.995), '1');
    assert.equal(formatAmount(2.004), '2');
  });

  it('falls back to clean decimals when not near a standard fraction', () => {
    assert.equal(formatAmount(0.2), '0.2');
    assert.equal(formatAmount(1.2), '1.2');
    assert.equal(formatAmount(0.35), '0.35');
    assert.equal(formatAmount(2.456), '2.46');
  });

  it('preserves tiny positive values without rounding them to zero', () => {
    assert.equal(formatAmount(0.005), '0.01');
    assert.equal(formatAmount(0.002), '0.002');
  });

  it('throws RangeError for negative or non-finite values', () => {
    assert.throws(() => formatAmount(-0.5), RangeError);
    assert.throws(() => formatAmount(NaN), RangeError);
    assert.throws(() => formatAmount(Infinity), RangeError);
  });
});

describe('formatUnit', () => {
  it('uses singular for amounts between 0 and 1 inclusive', () => {
    assert.equal(formatUnit(0.25, 'cup', 'cups'), 'cup');
    assert.equal(formatUnit(0.5, 'cup', 'cups'), 'cup');
    assert.equal(formatUnit(1, 'cup', 'cups'), 'cup');
    assert.equal(formatUnit(1, 'large egg', 'large eggs'), 'large egg');
  });

  it('uses plural for amounts above 1 or equal to 0', () => {
    assert.equal(formatUnit(1.5, 'cup', 'cups'), 'cups');
    assert.equal(formatUnit(2, 'large egg', 'large eggs'), 'large eggs');
    assert.equal(formatUnit(0, 'cup', 'cups'), 'cups');
  });

  it('keeps abbreviations unchanged when no plural is provided', () => {
    assert.equal(formatUnit(1, 'tbsp'), 'tbsp');
    assert.equal(formatUnit(3, 'tbsp'), 'tbsp');
    assert.equal(formatUnit(2, ''), '');
  });
});

describe('scaleRecipe', () => {
  const samplePancakes = {
    title: 'Classic Fluffy Pancakes',
    baseServings: 2,
    baseYield: { amount: 6, unit: 'pancake', unitPlural: 'pancakes' },
    ingredients: [
      { amount: 1, unit: 'cup', unitPlural: 'cups', name: 'all-purpose flour' },
      { amount: 0.75, unit: 'cup', unitPlural: 'cups', name: 'milk' },
      { amount: 1, unit: '', name: 'large egg', namePlural: 'large eggs' },
      { amount: 1.5, unit: 'tsp', name: 'baking powder' },
      { amount: null, unit: '', name: 'extra butter for the skillet' },
    ],
  };

  it('scales every ingredient and yield without mutating the original recipe', () => {
    const scaled = scaleRecipe(samplePancakes, 4);

    assert.equal(scaled.servings, 4);
    assert.equal(scaled.scaleFactor, 2);
    assert.equal(scaled.yield.scaledAmount, 12);
    assert.equal(scaled.yield.formattedAmount, '12');
    assert.equal(scaled.yield.displayUnit, 'pancakes');

    assert.equal(scaled.ingredients[0].scaledAmount, 2);
    assert.equal(scaled.ingredients[0].formattedAmount, '2');
    assert.equal(scaled.ingredients[0].displayUnit, 'cups');

    assert.equal(scaled.ingredients[1].scaledAmount, 1.5);
    assert.equal(scaled.ingredients[1].formattedAmount, '1 1/2');
    assert.equal(scaled.ingredients[1].displayUnit, 'cups');

    assert.equal(scaled.ingredients[2].formattedAmount, '2');
    assert.equal(scaled.ingredients[2].displayName, 'large eggs');

    assert.equal(scaled.ingredients[3].scaledAmount, 3);
    assert.equal(scaled.ingredients[3].formattedAmount, '3');
    assert.equal(scaled.ingredients[3].displayUnit, 'tsp');

    // Unmeasured / optional ingredient preserved cleanly
    assert.equal(scaled.ingredients[4].scaledAmount, null);
    assert.equal(scaled.ingredients[4].formattedAmount, '');
    assert.equal(scaled.ingredients[4].displayName, 'extra butter for the skillet');

    // Immutability check
    assert.equal(samplePancakes.ingredients[0].amount, 1);
    assert.equal(samplePancakes.baseServings, 2);
    assert.equal('servings' in samplePancakes, false);
  });

  it('scales down to 1 serving with kitchen fractions', () => {
    const scaled = scaleRecipe(samplePancakes, 1);

    assert.equal(scaled.yield.formattedAmount, '3');
    assert.equal(scaled.ingredients[0].formattedAmount, '1/2');
    assert.equal(scaled.ingredients[0].displayUnit, 'cup');
    assert.equal(scaled.ingredients[1].formattedAmount, '3/8');
    assert.equal(scaled.ingredients[3].formattedAmount, '3/4');
  });

  it('scales to 3 servings cleanly', () => {
    const scaled = scaleRecipe(samplePancakes, 3);

    assert.equal(scaled.yield.formattedAmount, '9');
    assert.equal(scaled.ingredients[0].formattedAmount, '1 1/2');
    assert.equal(scaled.ingredients[0].displayUnit, 'cups');
    assert.equal(scaled.ingredients[1].formattedAmount, '1 1/8');
    assert.equal(scaled.ingredients[3].formattedAmount, '2 1/4');
  });

  it('throws on invalid recipe inputs', () => {
    assert.throws(() => scaleRecipe(null, 2), TypeError);
    assert.throws(() => scaleRecipe({ baseServings: 2 }, 2), TypeError);
    assert.throws(() => scaleRecipe(samplePancakes, 0), RangeError);
  });
});
