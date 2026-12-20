import type { ReactNode } from "react";
import { Icon, type IconName } from "./icon";

/** Un état ou un rangement, en un mot ou deux. Ne se clique pas. */
export function Badge({ icon, children }: { icon?: IconName; children: ReactNode }) {
  return (
    <span className="badge">
      {icon && <Icon name={icon} />}
      {children}
    </span>
  );
}
