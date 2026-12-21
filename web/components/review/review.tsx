import type { ComponentProps } from "react";
import { getMe } from "@/app/decks/data";
import { ReviewFlow } from "./review-flow";

/** Une révision, telle qu'une page la charge. Changer de mode en commence une autre. */
export async function Review(props: Omit<ComponentProps<typeof ReviewFlow>, "hasAccount">) {
  const { kind } = await getMe();
  return <ReviewFlow key={props.mode} {...props} hasAccount={kind === "account"} />;
}
