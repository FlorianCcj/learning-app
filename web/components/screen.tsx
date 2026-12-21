import Link from "next/link";
import type { ReactNode } from "react";
import { MainNav } from "@/components/main-nav";
import { Icon } from "@/components/ui/icon";

type Back = { href: string; label: ReactNode };
type Props = {
  title: ReactNode;
  /** Écran d'où l'on vient. Sans lui, l'écran est de premier niveau et montre la navigation. */
  back?: Back;
  children: ReactNode;
};

/** Cadre de chaque écran. */
export function Screen({ title, back, children }: Props) {
  return (
    <div className="flex flex-1 flex-col lg:flex-row">
      {!back && <MainNav />}
      <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col gap-6 px-4 py-8 sm:px-6">
        <div className="flex flex-col items-start gap-2">
          {back && (
            <Link
              href={back.href}
              className="inline-flex min-h-11 items-center gap-2 underline wrap-anywhere"
            >
              <Icon name="decks" />
              {back.label}
            </Link>
          )}
          <h1 className="text-3xl wrap-anywhere">{title}</h1>
        </div>
        {children}
      </main>
    </div>
  );
}
