import type { components } from "@/lib/api/schema";

export type Access = components["schemas"]["AccessAnswer"];
export type RightName = components["schemas"]["RightName"];
/** Ce qui se partage : un deck, ou une carte seule. */
export type Target = { kind: components["schemas"]["TargetKind"]; id: string };
