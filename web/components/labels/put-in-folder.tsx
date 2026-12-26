"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { SelectField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, refused } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useAction } from "@/lib/use-send";
import { folderName } from "./folder-name";
import { useErrorText } from "@/lib/use-error-text";

type Folder = components["schemas"]["FolderAnswer"];
type Target = { deckId: string } | { cardId: string };

/** Ranger un objet dans un dossier, c'est le partager : seuls les dossiers où j'ai l'édition sont
 * proposés, et l'app dit combien de personnes y auront accès (D-68). */
export function PutInFolder({
  target,
  already,
  onSaved,
}: {
  target: Target;
  already: string[];
  onSaved?: () => void;
}) {
  const t = useTranslations("Folders");
  const errorText = useErrorText();
  const [folders, setFolders] = useState<Folder[]>();
  const { run: open, refusal } = useAction(async () => {
    const { data, refusal } = await attempt(browserApi.GET("/api/folders"));
    setFolders(data?.filter((one) => one.right !== "read" && !already.includes(one.id)));
    return refusal;
  });

  return (
    <>
      <Button variant="secondary" icon="folder" onClick={open}>
        {t("putIn")}
      </Button>
      {refusal && <Message kind="error">{errorText(refusal)}</Message>}
      {folders && (
        <FolderDialog
          target={target}
          folders={folders}
          onSaved={onSaved}
          onClose={() => setFolders(undefined)}
        />
      )}
    </>
  );
}

type Props = { target: Target; folders: Folder[]; onSaved?: () => void; onClose: () => void };

function FolderDialog({ target, folders, onSaved, onClose }: Props) {
  const t = useTranslations("Folders");
  const common = useTranslations("Confirm");
  const errorText = useErrorText();
  const router = useRouter();
  const [chosen, setChosen] = useState(folders[0]?.id ?? "");
  const folder = folders.find(({ id }) => id === chosen);
  const { run: put, refusal } = useAction(async () => {
    const label_id = chosen;
    const refusal = await refused(
      "deckId" in target
        ? browserApi.PUT("/api/labels/{label_id}/decks/{deck_id}", {
            params: { path: { label_id, deck_id: target.deckId } },
          })
        : browserApi.PUT("/api/labels/{label_id}/cards/{card_id}", {
            params: { path: { label_id, card_id: target.cardId } },
          }),
    );
    if (refusal) return refusal;
    onClose();
    onSaved?.();
    router.refresh();
  });

  return (
    <Dialog title={t("putIn")} onClose={onClose}>
      {folders.length === 0 ? (
        <p>{t("noFolder")}</p>
      ) : (
        <>
          <SelectField
            label={t("which")}
            value={chosen}
            onChange={({ target }) => setChosen(target.value)}
          >
            {folders.map((one) => (
              <option key={one.id} value={one.id}>
                {folderName(t, one)}
              </option>
            ))}
          </SelectField>
          {folder && (
            <Message kind="warning">{t("putInWarning", { count: folder.persons })}</Message>
          )}
          {refusal && <Message kind="error">{errorText(refusal)}</Message>}
        </>
      )}
      <div className="flex flex-wrap gap-3">
        {folders.length > 0 && <Button onClick={put}>{t("put")}</Button>}
        <Button variant="ghost" onClick={onClose}>
          {common("cancel")}
        </Button>
      </div>
    </Dialog>
  );
}
