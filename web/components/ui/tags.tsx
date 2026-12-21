import Link from "next/link";
import { Icon } from "./icon";

type Tag = { name: string; href?: string };

/** Des étiquettes, chacune avec son icône (D-69). */
export function Tags({ tags }: { tags: Tag[] }) {
  if (tags.length === 0) return null;
  return (
    <ul className="flex flex-wrap items-center gap-2">
      {tags.map(({ name, href }) => (
        <li key={name} className="wrap-anywhere">
          {href ? (
            <Link href={href} className="btn btn-secondary">
              <Icon name="tag" />
              {name}
            </Link>
          ) : (
            <span className="badge">
              <Icon name="tag" /> {name}
            </span>
          )}
        </li>
      ))}
    </ul>
  );
}
