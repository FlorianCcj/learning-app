/** Le nombre de caractères d'un code de secours. */
const LENGTH = 16;

/** Vrai si ce qui est tapé a la taille d'un seul code, quels que soient la casse et les séparateurs.
 * L'API dit si le code est bon : refuser ici un code qu'elle accepte fermerait un compte. Les
 * majuscules d'abord, comme elle : « ß » compte pour deux. */
export const isOneRecoveryCode = (typed: string): boolean =>
  typed.toUpperCase().match(/[\p{L}\p{N}]/gu)?.length === LENGTH;
