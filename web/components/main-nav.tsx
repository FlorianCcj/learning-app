"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Icon } from "@/components/ui/icon";

const ENTRIES = [
  { href: "/review", icon: "review", text: "review" },
  { href: "/decks", icon: "decks", text: "decks" },
  { href: "/catalog", icon: "catalog", text: "catalog" },
  { href: "/me", icon: "person", text: "me" },
] as const;

/** Sur les écrans de premier niveau : en bas sur téléphone, à gauche sur grand écran (D-99). */
export function MainNav() {
  const t = useTranslations("Nav");
  const path = usePathname();

  return (
    <nav
      aria-label={t("title")}
      className="sticky bottom-0 z-10 order-last flex border-t border-border bg-surface lg:static lg:order-first lg:w-48 lg:flex-col lg:gap-1 lg:border-t-0 lg:border-r lg:p-3"
    >
      {ENTRIES.map(({ href, icon, text }) => (
        <Link
          key={href}
          href={href}
          aria-current={path === href ? "page" : undefined}
          className="flex min-h-14 flex-1 flex-col items-center justify-center gap-1 rounded-field px-3 text-sm aria-[current=page]:font-bold aria-[current=page]:underline lg:min-h-11 lg:flex-none lg:flex-row lg:justify-start lg:gap-3 lg:text-base"
        >
          <Icon name={icon} />
          {t(text)}
        </Link>
      ))}
    </nav>
  );
}
