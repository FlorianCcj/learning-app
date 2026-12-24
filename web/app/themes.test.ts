import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { STYLES } from "./appearance.ts";

// Contraste WCAG AA des six thèmes (D-48), calculé sur les tokens eux-mêmes.

const css = readFileSync(new URL("./themes.css", import.meta.url), "utf8").replace(
  /\/\*[\s\S]*?\*\//g,
  "",
);

type Tokens = Record<string, string>;
const blocks = [...css.matchAll(/([^{}]+)\{([^{}]*)\}/g)].map(([, selector, body]) => ({
  selectors: selector.split(",").map((one) => one.trim()),
  tokens: Object.fromEntries(
    [...body.matchAll(/(--ui-[\w-]+):\s*([^;]+);/g)].map(([, name, value]) => [name, value]),
  ) as Tokens,
}));

function block(selector: string): Tokens {
  const found = blocks.filter(
    ({ selectors, tokens }) => selectors.includes(selector) && Object.keys(tokens).length,
  );
  assert.equal(found.length, 1, `one block for ${selector}`);
  return found[0].tokens;
}

function luminance(color: string): number {
  const hex = /^#([0-9a-f]{6})$/i.exec(color)?.[1];
  assert.ok(hex, `"${color}" is not a #rrggbb color`);
  const [r, g, b] = [0, 2, 4].map((at) => {
    const part = parseInt(hex.slice(at, at + 2), 16) / 255;
    return part <= 0.04045 ? part / 12.92 : ((part + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrast(one: string, other: string): number {
  const [light, dark] = [luminance(one), luminance(other)].sort((a, b) => b - a);
  return (light + 0.05) / (dark + 0.05);
}

const SURFACES = ["bg", "surface", "surface-2"];
const GRADES = ["again", "hard", "good", "easy"];
const on = (colors: string[], backgrounds: string[]) =>
  colors.flatMap((color) => backgrounds.map((background) => [color, background]));

const TEXT = [
  ...on(["fg", "muted", "danger", "secondary-fg"], SURFACES),
  ...on(["fg", "muted"], ["input-bg"]),
  ...on(["primary", "success", "warning", "info"], ["bg", "surface"]),
  ...on(["primary-fg"], ["primary", "primary-hover"]),
  ...on(["danger-fg"], ["danger"]),
  ...on(["badge-fg"], ["badge-bg"]),
  ...on(["on-grade"], GRADES.map((grade) => `grade-${grade}`)),
];
const SHAPES = [
  ...on(["border-strong", "secondary-border", "focus"], ["bg", "surface"]),
  ...on(["border-strong"], ["input-bg"]),
];

for (const style of STYLES) {
  const light = block(`[data-style="${style}"]`);
  const dark = block(`[data-style="${style}"][data-theme="dark"]`);

  for (const [theme, tokens] of [
    ["light", light],
    ["dark", { ...light, ...dark }],
  ] as const) {
    for (const [pairs, minimum, what] of [
      [TEXT, 4.5, "texts"],
      [SHAPES, 3, "borders and focus"],
    ] as const) {
      test(`${style} ${theme}: ${what} reach ${minimum}:1`, () => {
        const low = pairs
          .map(([color, background]) => ({
            pair: `${color} on ${background}`,
            ratio: contrast(tokens[`--ui-${color}`], tokens[`--ui-${background}`]),
          }))
          .filter(({ ratio }) => ratio < minimum)
          .map(({ pair, ratio }) => `${pair}: ${ratio.toFixed(2)}`);
        assert.deepEqual(low, []);
      });
    }
  }

  // Sinon un thème montré dans la page d'un autre (D-78) en prendrait les valeurs.
  test(`${style} defines every token`, () => {
    assert.deepEqual(Object.keys(light).sort(), Object.keys(block('[data-style="fiche"]')).sort());
  });
}
