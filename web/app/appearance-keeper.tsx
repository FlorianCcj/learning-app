"use client";

import { useLayoutEffect } from "react";
import { APPEARANCE, applyAppearance } from "./appearance";

/** En développement, React remonte le document et efface les attributs posés par le script. */
export function AppearanceKeeper() {
  useLayoutEffect(() => applyAppearance(APPEARANCE), []);
  return null;
}
