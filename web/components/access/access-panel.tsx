import { getLocale, getTranslations } from "next-intl/server";
import {
  getAccesses,
  getGroups,
  getInstance,
  getKnownPersons,
  getReadingLinks,
  getTransfer,
} from "@/app/decks/data";
import { TakeOut } from "@/components/labels/take-out";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { GroupShareForm } from "./group-share-form";
import { ReadingLinks } from "./reading-links";
import { RemoveAccess } from "./remove-access";
import { ShareForm } from "./share-form";
import { TransferPanel } from "./transfer-panel";
import type { Access, Target } from "./types";

/** Partager un objet, et voir qui y a accès et par quel chemin (D-53). */
type Props = { target: Target; confirm?: { items: number } };

export async function AccessPanel({ target, confirm }: Props) {
  const [t, locale, { entries, giveable }, known, instance, groups] = await Promise.all([
    getTranslations("Access"),
    getLocale(),
    getAccesses(target),
    getKnownPersons(),
    getInstance(),
    getGroups(),
  ]);
  // Le rôle de créateur ne se retire pas : seul le créateur le transmet (D-21).
  const creator = entries.some(({ is_me, origin }) => is_me && origin === "creator");
  const transfer = creator ? await getTransfer(target.kind, target.id) : null;
  const mine = groups.filter(({ role }) => role === "owner" || role === "moderator");
  const { reading_link_days: days, reading_link_uses: uses } = instance;
  // Un lien ouvre un deck ou un dossier, jamais une carte seule (D-97).
  const links = target.kind !== "card" && days !== null && uses !== null;
  const date = new Intl.DateTimeFormat(locale, { dateStyle: "long" });
  // Qui gère l'objet peut l'en sortir, même sans avoir accès au dossier (D-39).
  const folders = new Map(
    entries.flatMap(({ folder_id: id, via }) => (id ? [[id, via ?? ""] as const] : [])),
  );
  const item = target.kind === "card" ? { cardId: target.id } : { deckId: target.id };

  function nameOf({ name, origin, group }: Access) {
    if (group !== null) return t("groupName", { name: group });
    if (name === null) return t("hiddenInvitation");
    return origin === "invitation" ? name : `@${name}`;
  }

  return (
    <>
      <p>{t("original")}</p>
      <ShareForm
        target={target}
        giveable={giveable}
        known={known}
        confirm={confirm}
        byAddress={instance.share_by_address}
      />
      {mine.length > 0 && <GroupShareForm target={target} giveable={giveable} groups={mine} />}
      <section className="flex flex-col gap-3">
        <h2 className="text-xl">{t("who")}</h2>
        <ul className="flex flex-col gap-3">
          {entries.map((entry, index) => (
            <li key={entry.id ?? `${index}`}>
              <Card className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex min-w-0 flex-col gap-1 wrap-anywhere">
                  <span className="font-semibold">{nameOf(entry)}</span>
                  <span className="text-sm text-muted">
                    {[
                      entry.is_me && t("me"),
                      t(`origins.${entry.origin}`, { via: entry.via ?? "" }),
                      entry.given_by_me && t("byMe"),
                      entry.expires_at &&
                        t("expires", { date: date.format(new Date(entry.expires_at)) }),
                    ]
                      .filter(Boolean)
                      .join(" · ")}
                  </span>
                  {entry.origin === "invitation" && entry.name && (
                    <span className="text-sm text-muted">{t("onlyYou")}</span>
                  )}
                </div>
                <div className="flex flex-wrap items-center gap-3">
                  <Badge>{t(`rights.${entry.right}`)}</Badge>
                  {entry.id && entry.removable && (
                    <RemoveAccess access={{ ...entry, id: entry.id }} leaveTo="/decks" />
                  )}
                </div>
              </Card>
            </li>
          ))}
        </ul>
      </section>
      {folders.size > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="text-xl">{t("folders")}</h2>
          <p>{t("foldersAbout")}</p>
          <ul className="flex flex-col gap-3">
            {[...folders].map(([id, name]) => (
              <li key={id}>
                <Card className="flex flex-wrap items-center justify-between gap-3">
                  <span className="min-w-0 font-semibold wrap-anywhere">{name}</span>
                  <TakeOut labelId={id} item={item} name={name} tag={false} />
                </Card>
              </li>
            ))}
          </ul>
        </section>
      )}
      {links && (
        <ReadingLinks
          target={target}
          links={await getReadingLinks(target)}
          proposed={{ days, uses }}
        />
      )}
      {creator && <TransferPanel target={target} state={transfer} />}
    </>
  );
}
