import assert from "node:assert/strict";
import { test } from "node:test";
import type { Paragraph, PhrasingContent } from "mdast";
import { remarkHighlight } from "./highlight.ts";

const text = (value: string): PhrasingContent => ({ type: "text", value });
const strong = (value: string): PhrasingContent => ({ type: "strong", children: [text(value)] });

function read(...children: PhrasingContent[]) {
  const paragraph: Paragraph = { type: "paragraph", children };
  remarkHighlight()({ type: "root", children: [paragraph] });
  return paragraph.children;
}
const mark = (...children: PhrasingContent[]) => ({
  type: "emphasis",
  children,
  data: { hName: "mark" },
});

test("the filled hole stands out, even with other marks inside", () => {
  assert.deepEqual(read(text("l'==ATP==, oui")), [text("l'"), mark(text("ATP")), text(", oui")]);
  assert.deepEqual(read(text("a =="), strong("b"), text("== c")), [
    text("a "),
    mark(strong("b")),
    text(" c"),
  ]);
});

test("a mark left alone stays as it is", () => {
  assert.deepEqual(read(text("si a == b")), [text("si a "), text("=="), text(" b")]);
});
