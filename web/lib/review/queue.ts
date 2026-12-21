// L'ordre des cartes pendant une session. Quand une carte revient : c'est l'API qui le dit.

type Asked = { id: string; part: string };
type Queued = Asked & { again_at: string | null };

const waitsUntil = (card: Queued) => (card.again_at ? Date.parse(card.again_at) : 0);

/**
 * Une carte « à revoir » dont l'attente est finie, puis les autres cartes. S'il ne reste que des
 * cartes qui attendent, elles reviennent tout de suite.
 */
export function nextCard<Card extends Queued>(queue: readonly Card[], now: number) {
  const failed = queue
    .filter((card) => card.again_at)
    .sort((one, other) => waitsUntil(one) - waitsUntil(other));
  return (
    failed.find((card) => waitsUntil(card) <= now) ??
    queue.find((card) => !card.again_at) ??
    failed[0]
  );
}

export const withoutCard = <Card extends Queued>(queue: readonly Card[], done: Asked) =>
  queue.filter((card) => card.id !== done.id || card.part !== done.part);

/** Remet une carte dans la session, dans son nouvel état. */
export const withCard = <Card extends Queued>(queue: readonly Card[], card: Card) => [
  ...withoutCard(queue, card),
  card,
];

/** UUID version 4. `crypto.randomUUID` n'existe qu'en HTTPS ou sur localhost. */
export function newRatingId() {
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  bytes[6] = (bytes[6] & 0x0f) | 0x40;
  bytes[8] = (bytes[8] & 0x3f) | 0x80;
  const hex = Array.from(bytes, (byte) => byte.toString(16).padStart(2, "0")).join("");
  return hex.replace(/^(.{8})(.{4})(.{4})(.{4})(.{12})$/, "$1-$2-$3-$4-$5");
}
