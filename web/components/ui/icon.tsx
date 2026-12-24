// Jeu d'icônes de l'app (D-105), dessinées pour elle dans docs/storyboards.html.
const PATHS = {
  bell: "M4 7a4 4 0 0 1 8 0c0 3.5 1.5 4.5 1.5 4.5h-11S4 10.5 4 7zM6.8 13.8h2.4",
  catalog:
    "M8 14.5a6.5 6.5 0 1 0 0-13 6.5 6.5 0 0 0 0 13zM10.5 5.5l-1.5 3.5-3.5 1.5 1.5-3.5z",
  decks: "M2 4.5h9v9H2zM5 4.5v-2.5h9v9h-3",
  folder: "M1.5 4h4.5l1.5 2h7v7h-13z",
  group:
    "M6 7.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5zM1.5 13.5a4.5 4.5 0 0 1 9 0M11 3a2.5 2.5 0 0 1 0 4.5M12.5 9.8a4.5 4.5 0 0 1 2 3.7",
  info: "M8 14.5a6.5 6.5 0 1 0 0-13 6.5 6.5 0 0 0 0 13zM8 7.5v3.5M8 5h.01",
  person: "M8 8a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM2.5 14.5a5.5 5.5 0 0 1 11 0",
  review: "M13.5 8a5.5 5.5 0 1 1-1.7-4M13.5 1.5V4.5h-3",
  tag: "M2 2h5.5L14 8.5 8.5 14 2 7.5zM5 5h.01",
  warning: "M8 2 14.5 13.5h-13zM8 6.5v3M8 11.5h.01",
} as const;

export type IconName = keyof typeof PATHS;
export const ICON_NAMES = Object.keys(PATHS) as IconName[];

/** Toujours avec un texte : l'icône est cachée aux lecteurs d'écran (D-69, D-83). */
export function Icon({ name }: { name: IconName }) {
  return (
    <svg
      viewBox="0 0 16 16"
      aria-hidden="true"
      className="inline-block size-[1.15em] flex-none align-[-0.2em]"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.5"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d={PATHS[name]} />
    </svg>
  );
}
