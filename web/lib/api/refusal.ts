// Ce que l'API refuse, par un code que le site traduit (D-86).

/** Un texte par code dans messages/, sous « Errors ». Un code inconnu devient `unexpected`. */
export const ERROR_CODES = [
  "access_not_found",
  "account_being_deleted",
  "account_changed",
  "account_required",
  "account_without_password",
  "age_not_declared",
  "already_admin",
  "already_contested",
  "anki_collection_package",
  "anki_file_too_big",
  "anki_too_big",
  "anki_too_slow",
  "anki_unreadable",
  "anki_version_unknown",
  "back_empty",
  "back_too_long",
  "card_changed",
  "card_error_not_found",
  "card_not_found",
  "card_of_someone_else",
  "codes_not_received",
  "copy_failed",
  "current_password_blocked",
  "current_password_wrong",
  "deck_being_deleted",
  "deck_deleted",
  "deck_not_found",
  "deck_not_public",
  "deletion_not_found",
  "email_invalid",
  "email_not_verified",
  "email_taken",
  "encoding_unknown",
  "exam_date_missing",
  "exam_date_past",
  "exam_not_found",
  "exam_too_far",
  "exam_without_target",
  "file_too_big",
  "first_name_too_long",
  "format_not_supported",
  "front_empty",
  "front_too_long",
  "front_without_hole",
  "group_code_not_valid",
  "group_link_days",
  "group_link_not_found",
  "group_link_unlimited",
  "group_link_used_up",
  "group_link_uses",
  "group_name_taken",
  "group_not_found",
  "guest_cards_limit",
  "heir_not_possible",
  "import_empty",
  "import_not_found",
  "install_code_blocked",
  "install_code_wrong",
  "invalid_request",
  "invitation_not_found",
  "join_request_not_found",
  "label_empty",
  "label_exists",
  "label_holds_others",
  "label_is_folder",
  "label_not_found",
  "label_too_long",
  "language_not_valid",
  "last_name_too_long",
  "member_not_found",
  "message_empty",
  "message_too_long",
  "name_empty",
  "name_too_long",
  "network",
  "not_a_folder",
  "notification_imposed",
  "password_too_long",
  "password_too_short",
  "person_unknown",
  "progress_not_shared",
  "pseudonym_invalid",
  "pseudonym_taken",
  "public_tag_too_long",
  "rating_not_found",
  "rating_not_last",
  "rating_outdated",
  "rating_too_old",
  "reading_link_days",
  "reading_link_not_found",
  "reading_link_target",
  "reading_link_used_up",
  "reading_link_uses",
  "reading_links_disabled",
  "recovery_code_invalid",
  "recovery_unanswered",
  "recovery_wrong",
  "removal_not_found",
  "renewal_unanswered",
  "report_not_found",
  "republish_needs_admin",
  "right_too_low",
  "separator_invalid",
  "share_needs_pseudonym",
  "share_with_creator",
  "share_with_self",
  "show_name_missing",
  "sign_in_blocked",
  "sign_in_expired",
  "sign_in_failed",
  "sign_in_wrong",
  "sign_up_unanswered",
  "too_many_cards",
  "too_many_labels",
  "too_many_public_tags",
  "too_many_requests",
  "transfer_label_holds_others",
  "transfer_not_found",
  "transfer_to_self",
  "unexpected",
] as const;
export type ErrorCode = (typeof ERROR_CODES)[number];

/** `detail` : ce que l'API a vraiment répondu, quand le site ne le connaît pas (D-150). */
export type Refusal = { code: ErrorCode; limit: number; detail?: string };

type Answer<Data> = {
  data?: Data;
  error?: { detail?: unknown; limit?: number | null };
  response?: { status: number };
};

const isKnown = (code: unknown): code is ErrorCode =>
  ERROR_CODES.some((known) => known === code);

export const toRefusal = (error: Answer<never>["error"], status?: number): Refusal => {
  const limit = error?.limit ?? 0;
  const detail = typeof error?.detail === "string" ? error.detail : undefined;
  if (isKnown(detail)) return { code: detail, limit };
  return {
    code: "unexpected",
    limit,
    detail: detail ?? (status ? `http_${status}` : undefined),
  };
};

/** Le code montré avec chaque erreur, pour savoir d'où elle vient (D-150). */
export const shownCode = (refusal: Refusal): string => refusal.detail ?? refusal.code;

/** Sans réponse, l'action a peut-être eu lieu : un autre texte que « Rien n'est enregistré », avec
 * le même code montré. Un refus clair reste tel quel. */
export const unanswered = (refusal: Refusal, code: ErrorCode): Refusal =>
  refusal.code === "network" || refusal.code === "unexpected"
    ? { ...refusal, code, detail: shownCode(refusal) }
    : refusal;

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
  return { refusal: toRefusal(answer.error, answer.response?.status) };
}

/** Pour un appel qui ne renvoie rien quand il réussit. Le statut décide : une erreur sans contenu
 * arrive ici sans `error`. */
export const refused = async (
  call: Promise<{ error?: Answer<never>["error"]; response: Pick<Response, "ok" | "status"> }>,
) =>
  (
    await attempt(
      call.then(({ error, response }) => (response.ok ? { data: true } : { error, response })),
    )
  ).refusal;

/** Champ à corriger : « front_too_long » concerne `front`. */
export const fieldOf = <Field extends string>(
  refusal: Refusal | undefined,
  fields: readonly Field[],
): Field | undefined => fields.find((field) => refusal?.code.startsWith(`${field}_`));
