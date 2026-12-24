import test from 'node:test';
import assert from 'node:assert/strict';
import { copyFileSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

// Copy only the loader into an isolated synthetic project; never touch real snapshots.
const root = mkdtempSync(path.join(tmpdir(), 'mmi-loader-'));
const lib = path.join(root, 'site/src/lib');
mkdirSync(lib, { recursive: true });
mkdirSync(path.join(root, 'data'));
copyFileSync(new URL('../src/lib/data.ts', import.meta.url), path.join(lib, 'data.ts'));
const originalCwd = process.cwd();
process.chdir(path.join(root, 'site'));
const { loadReading } = await import(pathToFileURL(path.join(lib, 'data.ts')).href);
const snapshot = path.join(root, 'data/latest.json');

test('missing or invalid snapshots are unavailable, not measured zero', () => {
  try {
    assert.equal(loadReading(), null, 'missing snapshot');
    for (const raw of ['', '{', '{}', 'null', '[]', '{"value":"0"}', '{"value":-1}', '{"value":101}', '{"value":1e999}']) {
      writeFileSync(snapshot, raw);
      assert.equal(loadReading(), null, raw);
    }
  } finally {
    rmSync(snapshot, { force: true });
  }
});

test('valid zero remains a real reading', () => {
  writeFileSync(snapshot, JSON.stringify({ value: 0, zone: 'Extreme Fear' }));
  const reading = loadReading();
  assert.equal(reading.value.toFixed(1), '0.0');
  assert.equal(reading.zone, 'Extreme Fear');
});

test('invalid comparisons stay unavailable without hiding the valid current reading', () => {
  const invalid = [null, 'NaN', 'Infinity', -1, 101, true, {}, 1e999];
  for (const value of invalid) {
    writeFileSync(snapshot, JSON.stringify({ value: 42, comparisons: [
      { label: 'Yesterday', value, zone: 'Extreme Greed' },
      { label: 'Last week', value: 0, zone: 'Extreme Fear' },
    ] }));
    const reading = loadReading();
    assert.equal(reading.value, 42);
    assert.equal(reading.comparisons[0].value, null);
    assert.equal(reading.comparisons[0].zone, '');
    assert.equal(reading.comparisons[1].value, 0);
  }
});

test.after(() => {
  process.chdir(originalCwd);
  rmSync(root, { recursive: true, force: true });
});
