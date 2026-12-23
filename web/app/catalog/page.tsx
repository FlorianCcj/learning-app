import type { Metadata } from "next";
import Link from "next/link";
import { getLocale, getTranslations } from "next-intl/server";
import { getCatalog, getMe } from "@/app/decks/data";
import { SignInLink } from "@/components/account/sign-in-link";
import { Screen } from "@/components/screen";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { CatalogFilters } from "./catalog-filters";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Catalog"))("title") };
}

const one = (value: string | string[] | undefined) => (Array.isArray(value) ? value[0] : value);

/** Les decks publics, pour les comptes seulement (D-46). Les étiquettes publiques se combinent. */
export default async function CatalogPage({ searchParams }: PageProps<"/catalog">) {
  const [query, t, decks, locale, { kind }] = await Promise.all([
    searchParams,
    getTranslations("Catalog"),
    getTranslations("Decks"),
    getLocale(),
    getMe(),
  ]);
  if (kind !== "account") {
    return (
      <Screen title={t("title")}>
        <p>{t("accountNeeded")}</p>
        <div>
          <SignInLink destination="/catalog" />
        </div>
      </Screen>
    );
  }
  const tags = (one(query.tags) ?? "")
    .split(",")
    .map((tag) => tag.trim())
    .filter(Boolean);
  const filters = {
    text: one(query.text) ?? "",
    tags,
    language: one(query.language) || undefined,
  };
  const { found, refusal } = await getCatalog(filters);
  const languages = new Intl.DisplayNames([locale], { type: "language" });

  return (
    <Screen title={t("title")}>
      <p>{t("about")}</p>
      <CatalogFilters
        values={{ text: filters.text, tags: tags.join(", "), language: filters.language ?? "" }}
        refusal={refusal}
      />
      {found && (
        <p aria-live="polite" className="font-semibold">
          {t("found", { count: found.length })}
        </p>
      )}
      <ul className="flex flex-col gap-3">
        {found?.map((deck) => (
          <li key={deck.id}>
            <Card className="flex flex-col gap-2">
              <Link
                href={`/decks/${deck.id}`}
                className="font-semibold underline wrap-anywhere"
              >
                {deck.name}
              </Link>
              <span className="text-sm text-muted">
                {[
                  decks("count", { count: deck.card_count }),
                  deck.creator && t("by", { name: `@${deck.creator}` }),
                  deck.language && languages.of(deck.language),
                ]
                  .filter(Boolean)
                  .join(" · ")}
              </span>
              {deck.public_tags.length > 0 && (
                <div className="flex flex-wrap gap-2">
                  {deck.public_tags.map((tag) => (
                    <Badge key={tag}>{tag}</Badge>
                  ))}
                </div>
              )}
            </Card>
          </li>
        ))}
      </ul>
    </Screen>
  );
}
