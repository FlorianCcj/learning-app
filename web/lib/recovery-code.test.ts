import assert from "node:assert/strict";
import { test } from "node:test";
import { isOneRecoveryCode } from "./recovery-code.ts";

const CODE = "ABCD-EFGH-JKMN-PQRS";
const SERIES = [CODE, "2345-6789-TUVW-XYZA", "BCDE-FGHJ-KMNP-QRST"];

// Refuser ici un code que l'API accepte ferme son compte à quelqu'un : voir `read_code`, dans
// api/src/learning_app_api/domain/codes.py.
test("un seul code, de quelque façon qu'on l'écrive : ni moins, ni plus", () => {
  for (const typed of [
    CODE,
    CODE.toLowerCase(),
    CODE.replaceAll("-", ""),
    ` ${CODE.replaceAll("-", " ")} `,
    CODE.replaceAll("-", "\t"),
    CODE.replaceAll("-", " - "),
    // Un traitement de texte change les tirets et les espaces.
    CODE.replaceAll("-", "\u2013"),
    CODE.replaceAll("-", "\u2011"),
    CODE.replaceAll("-", "\u00a0"),
    // L'API met en majuscules avant de compter : cette lettre en devient deux.
    "abcd-efgh-jkmn-pqß",
  ]) {
    assert.ok(isOneRecoveryCode(typed), JSON.stringify(typed));
  }

  for (const typed of [
    "",
    " - ",
    CODE.slice(0, -1),
    `${CODE}T`,
    `${CODE} ${CODE}`,
    SERIES.join(""),
    `Learning App, codes de secours ${SERIES.join(" ")}`,
  ]) {
    assert.ok(!isOneRecoveryCode(typed), JSON.stringify(typed));
  }
});
