// Ce que l'API refuse, par un code que le site traduit (D-86).

/** Un texte par code dans messages/, sous « Errors ». Un code inconnu devient `unexpected`. */
export const ERROR_CODES = [
  "account_required",
  "back_empty",
  "back_too_long",
  "card_not_found",
  "deck_not_found",
  "encoding_unknown",
  "exam_date_missing",
  "exam_date_past",
  "exam_not_found",
  "exam_too_far",
  "exam_without_target",
  "file_too_big",
  "format_not_supported",
  "front_empty",
  "front_too_long",
  "front_without_hole",
  "import_empty",
  "import_not_found",
  "label_empty",
  "label_exists",
  "label_not_found",
  "label_too_long",
  "name_empty",
  "name_too_long",
  "network",
  "public_tag_too_long",
  "rating_not_found",
  "rating_not_last",
  "rating_outdated",
  "rating_too_old",
  "right_too_low",
  "separator_invalid",
  "too_many_cards",
  "too_many_public_tags",
  "unexpected",
] as const;
export type ErrorCode = (typeof ERROR_CODES)[number];

export type Refusal = { code: ErrorCode; limit: number };

type Answer<Data> = { data?: Data; error?: { detail?: string; limit?: number | null } };

const isKnown = (code: string | undefined): code is ErrorCode =>
  ERROR_CODES.some((known) => known === code);

/** Attend la réponse. Une coupure du réseau est un refus comme un autre : rien n'est perdu. */
export async function attempt<Data>(
  call: Promise<Answer<Data>>,
): Promise<{ data: Data; refusal?: undefined } | { data?: undefined; refusal: Refusal }> {
  let answer: Answer<Data>;
  try {
    answer = await call;
  } catch {
    return { refusal: { code: "network", limit: 0 } };
  }
  if (answer.data !== undefined) return { data: answer.data };
  const code = answer.error?.detail;
  return {
    refusal: { code: isKnown(code) ? code : "unexpected", limit: answer.error?.limit ?? 0 },
  };
}

/** Pour un appel qui ne renvoie rien quand il réussit. */
export const refused = async (call: Promise<{ error?: Answer<never>["error"] }>) =>
  (await attempt(call.then(({ error }) => (error ? { error } : { data: true })))).refusal;

/** Champ à corriger : « front_too_long » concerne `front`. */
export const fieldOf = <Field extends string>(
  refusal: Refusal | undefined,
  fields: readonly Field[],
): Field | undefined => fields.find((field) => refusal?.code.startsWith(`${field}_`));
