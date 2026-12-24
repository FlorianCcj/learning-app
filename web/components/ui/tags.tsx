import Link from "next/link";
import { Icon, type IconName } from "./icon";

type Tag = { name: string; href?: string; icon?: IconName };

/** Des étiquettes ou des dossiers, chacun avec son icône (D-69). */
export function Tags({ tags }: { tags: Tag[] }) {
  if (tags.length === 0) return null;
  return (
    <ul className="flex flex-wrap items-center gap-2">
      {tags.map(({ name, href, icon = "tag" }) => (
        <li key={name} className="wrap-anywhere">
          {href ? (
            <Link href={href} className="btn btn-secondary">
              <Icon name={icon} />
              {name}
            </Link>
          ) : (
            <span className="badge">
              <Icon name={icon} /> {name}
            </span>
          )}
        </li>
      ))}
    </ul>
  );
}
