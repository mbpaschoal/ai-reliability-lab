const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const test = require('node:test');

function start() {
  const source = fs.readFileSync(path.join(__dirname, 'docs/v1/economy.js'), 'utf8');
  const economy = vm.runInNewContext(source + '\n economy');
  const elements = new Map();
  function target(key) {
    if (!elements.has(key)) {
      const attributes = new Map();
      elements.set(key, {
        id: 'eco-' + key, attributes,
        setAttribute(name, value) { attributes.set(name, value); },
        ownerDocument: {getElementById(id) { return target(id.slice(4)); }},
      });
    }
    return elements.get(key);
  }
  function change(key, value, badInput = false) {
    const input = target(key);
    input.value = value;
    input.validity = {badInput};
    assert.equal(economy.update(input), true);
    return input;
  }
  return {economy, change, target};
}

test('base, sensitivity, horizon and profile volumes', () => {
  const {economy, change, target} = start();
  const {base, conservative, optimistic} = economy.snapshot().scenarios;
  assert.equal(base.hours, 30);
  assert.equal(base.capacity, 3600);
  assert.equal(base.benefit, 1800);
  assert.equal(base.cost, 1600);
  assert.equal(base.net, 200);
  assert.equal(base.roi, 0.125);
  assert.equal(base.payback, 4);
  assert.equal(conservative.net, -1150);
  assert.equal(optimistic.net, 2450);
  change('profile', 'provider');
  assert.equal(target('volume').value, 1500);
  assert.equal(economy.snapshot().scenarios.base.hours, 150);
  assert.equal(economy.snapshot().net, 7400);
  change('months', '1');
  assert.equal(economy.snapshot().net, 900);
  assert.match(economy.render(true), /Legal services provider/);
  assert.match(economy.render(false), /value="1500"/);
});

test('zero adoption, zero cost, and negative savings', () => {
  const {economy, change} = start();
  change('adoption', '0');
  assert.equal(economy.snapshot().scenarios.base.hours, 0);
  assert.equal(economy.snapshot().net, -1600);
  change('initial', '0');
  change('recurring', '0');
  assert.equal(economy.snapshot().net, 0);
  assert.equal(economy.snapshot().scenarios.base.roi, null);
  assert.match(economy.render(false), /Indefinido com custo zero/);
  change('adoption', '50');
  change('minutes', '-2');
  assert.equal(economy.snapshot().scenarios.base.benefit, -3600);
  assert.equal(economy.snapshot().net, -3600);
  assert.equal(economy.snapshot().scenarios.base.payback, null);
});

test('malformed or incomplete inputs stop the estimate, recovery updates only outputs', () => {
  const {economy, change, target} = start();
  economy.render(true);
  for (const value of ['', '1.1', '1e9', '<script>', 'Infinity']) {
    const input = change('volume', value);
    assert.equal(input.attributes.get('aria-invalid'), 'true');
    assert.equal(economy.snapshot().valid, false);
    assert.equal(economy.snapshot().net, null);
    assert.match(target('status').textContent, /paused/);
    assert.doesNotMatch(economy.render(true), /<script>/);
  }
  const input = change('volume', '200', true);
  assert.equal(economy.snapshot().valid, false);
  assert.equal(change('volume', '200'), input);
  assert.equal(input.attributes.get('aria-invalid'), 'false');
  assert.equal(economy.snapshot().net, -400);
  assert.match(target('status').textContent, /Updated base balance/);
  assert.equal(economy.update({id: 'other'}), false);
  economy.reset();
  assert.equal(economy.snapshot().net, 200);
});
