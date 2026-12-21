import type { components } from "@/lib/api/schema";

export type Access = components["schemas"]["AccessAnswer"];
export type RightName = components["schemas"]["RightName"];
/** Ce qui se partage : un deck, une carte seule, ou une étiquette, qui devient un dossier. */
export type Target = { kind: components["schemas"]["TargetKind"]; id: string };
