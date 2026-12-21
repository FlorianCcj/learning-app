import type { Emphasis, Nodes, Paragraph, PhrasingContent } from "mdast";

const MARK = "==";

/** Greffon Markdown : `==mot==` devient un texte mis en évidence. L'API marque ainsi le trou
 * rempli d'une carte. Une marque seule reste telle quelle. */
export function remarkHighlight() {
  return (tree: Nodes) => visit(tree);
}

function visit(node: Nodes) {
  if (!("children" in node)) return;
  for (const child of node.children) visit(child);
  const holdsText = node.children.some((child) => child.type === "text" && child.value.includes(MARK));
  if (holdsText) (node as Paragraph).children = highlight((node as Paragraph).children);
}

function highlight(children: PhrasingContent[]): PhrasingContent[] {
  const done: PhrasingContent[] = [];
  let open: PhrasingContent[] | undefined;
  for (const child of children) {
    const pieces = child.type === "text" ? child.value.split(MARK) : undefined;
    if (!pieces) {
      (open ?? done).push(child);
      continue;
    }
    pieces.forEach((value, index) => {
      if (index > 0) {
        if (open) {
          const marked: Emphasis = { type: "emphasis", children: open, data: { hName: "mark" } };
          done.push(marked);
          open = undefined;
        } else {
          open = [];
        }
      }
      if (value) (open ?? done).push({ type: "text", value });
    });
  }
  return open ? [...done, { type: "text", value: MARK }, ...open] : done;
}
