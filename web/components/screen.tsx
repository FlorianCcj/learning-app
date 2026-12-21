import Link from "next/link";
import type { ReactNode } from "react";
import { Icon } from "@/components/ui/icon";

type Back = { href: string; label: ReactNode };

/** Cadre de chaque écran : un titre, et le chemin vers l'écran d'où l'on vient. */
export function Screen({ title, back, children }: { title: ReactNode; back?: Back; children: ReactNode }) {
  return (
    <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col gap-6 px-4 py-8 sm:px-6">
      <div className="flex flex-col items-start gap-2">
        {back && (
          <Link href={back.href} className="inline-flex min-h-11 items-center gap-2 underline wrap-anywhere">
            <Icon name="decks" />
            {back.label}
          </Link>
        )}
        <h1 className="text-3xl wrap-anywhere">{title}</h1>
      </div>
      {children}
    </main>
  );
}
