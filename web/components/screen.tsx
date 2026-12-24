import Link from "next/link";
import type { ReactNode, Ref } from "react";
import { MainNav } from "@/components/main-nav";
import { Icon } from "@/components/ui/icon";

type Back = {
  href: string;
  label: ReactNode;
  /** Pour partir autrement que par le lien, qui garde cette page dans l'historique. */
  leave?: () => void;
};
type Props = {
  title: ReactNode;
  /** Écran d'où l'on vient. Sans lui, l'écran est de premier niveau et montre la navigation. */
  back?: Back;
  /** Pour donner le focus au titre, quand l'écran change sans changer d'adresse. */
  titleRef?: Ref<HTMLHeadingElement>;
  children: ReactNode;
};

/** Cadre de chaque écran. */
export function Screen({ title, back, titleRef, children }: Props) {
  const leave = back?.leave;
  return (
    <div className="flex flex-1 flex-col lg:flex-row">
      {!back && <MainNav />}
      <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col gap-6 px-4 py-8 sm:px-6">
        <div className="flex flex-col items-start gap-2">
          {back && (
            <Link
              href={back.href}
              onNavigate={
                leave &&
                ((event) => {
                  event.preventDefault();
                  leave();
                })
              }
              className="inline-flex min-h-11 items-center gap-2 underline wrap-anywhere"
            >
              <Icon name="decks" />
              {back.label}
            </Link>
          )}
          <h1 ref={titleRef} tabIndex={titleRef ? -1 : undefined} className="text-3xl wrap-anywhere">
            {title}
          </h1>
        </div>
        {children}
      </main>
    </div>
  );
}
