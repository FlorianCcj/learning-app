import { useTranslations } from "next-intl";
import { byReason, firstLines, type Note } from "@/lib/imports/notes";

/** Ce qui n'est pas devenu une carte, avec la raison et les lignes à regarder. */
export function Notes({ notes }: { notes: Note[] }) {
  const t = useTranslations("Import");
  if (notes.length === 0) return null;

  return (
    <section className="flex flex-col gap-2">
      <h3 className="text-xl">{t("toKnow")}</h3>
      <ul className="flex list-disc flex-col gap-1 pl-5 wrap-anywhere">
        {byReason(notes).map(({ reason, notes }) => (
          <li key={reason}>
            {t(`reasons.${reason}`, { count: notes.length })}{" "}
            <span className="text-muted">
              {t("lines", { count: notes.length, lines: firstLines(notes) })}
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}
