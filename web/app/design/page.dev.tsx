import { connection } from "next/server";
import { STYLES } from "@/app/appearance";
import { Badge } from "@/components/ui/badge";
import { Button, ButtonDownload, ButtonLink } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { ConfirmButton } from "@/components/ui/confirm";
import {
  CheckboxField,
  ChoiceField,
  FileField,
  SelectField,
  TextAreaField,
  TextField,
} from "@/components/ui/field";
import { Icon, ICON_NAMES } from "@/components/ui/icon";
import { Markdown } from "@/components/ui/markdown";
import { Menu } from "@/components/ui/menu";
import { Message } from "@/components/ui/message";
import { Tags } from "@/components/ui/tags";

// Les composants dans les six thèmes, sur /design. En développement seulement : l'extension
// `.dev.tsx` n'est pas lue en production (next.config.ts).

const THEMES = STYLES.flatMap((style) =>
  (["light", "dark"] as const).map((theme) => ({ style, theme })),
);

function Components() {
  return (
    <>
      <div className="flex flex-wrap gap-3">
        <Button>Réviser</Button>
        <Button variant="secondary">Modifier</Button>
        <Button variant="ghost">Annuler</Button>
        <Button variant="danger">Supprimer le deck</Button>
        <Button disabled>Indisponible</Button>
        <ButtonLink href="/design" variant="secondary" icon="decks">
          Un lien
        </ButtonLink>
        <ButtonDownload href="/exemple.csv">Télécharger</ButtonDownload>
      </div>
      <TextField label="Nom du deck" hint="Visible des personnes avec qui il est partagé." />
      <TextField
        label="Pseudonyme"
        defaultValue="lina"
        hint="Lettres et chiffres."
        error="Ce pseudonyme est déjà pris."
      />
      <TextAreaField label="Recto" placeholder="Où se trouve l'ADN ?" />
      <SelectField label="Droit" defaultValue="read">
        <option value="read">Lecture</option>
        <option value="edit">Édition</option>
      </SelectField>
      <FileField label="Fichier" />
      <ChoiceField
        label="Type"
        options={[
          { value: "one_way", label: "Recto/verso" },
          { value: "cloze", label: "À trous" },
        ]}
        value="cloze"
        onChange={() => undefined}
      />
      <Markdown>{"Le **noyau** contient l'==ADN==."}</Markdown>
      <ConfirmButton label="Supprimer" onConfirm={async () => undefined}>
        La carte disparaît.
      </ConfirmButton>
      <CheckboxField label="Importer aussi les doublons" />
      <Menu title="Actions">
        <Button variant="secondary">Suspendre</Button>
      </Menu>
      <Message>Sans compte, vos decks restent liés à ce navigateur.</Message>
      <Message kind="warning">450 cartes sur 500 sans compte.</Message>
      <Message kind="error">Rien n&apos;est enregistré : la connexion a échoué.</Message>
      <Card paper>
        <h3 className="text-xl">Quel organite produit l&apos;énergie ?</h3>
        <p className="mt-2">La mitochondrie</p>
      </Card>
      <Card>
        <p>Biologie · La cellule</p>
        <p className="text-sm text-muted">48 cartes, 8 à réviser</p>
      </Card>
      <div className="flex flex-wrap gap-2">
        <Badge>Public</Badge>
        <Badge icon="tag">Partiel</Badge>
        <Badge icon="folder">Maths</Badge>
        <Badge icon="group">2nde</Badge>
      </div>
      <Tags tags={[{ name: "Partiel", href: "/design" }, { name: "Anglais" }]} />
      <ul className="flex flex-wrap gap-4 text-sm">
        {ICON_NAMES.map((name) => (
          <li key={name}>
            <Icon name={name} /> {name}
          </li>
        ))}
      </ul>
    </>
  );
}

export default async function DesignPage() {
  await connection();
  return (
    <main className="grid flex-1 gap-4 p-4 md:grid-cols-2">
      {THEMES.map(({ style, theme }) => (
        <section
          key={`${style}-${theme}`}
          data-style={style}
          data-theme={theme}
          className="flex min-w-0 flex-col gap-5 border border-border-strong bg-background p-5 font-sans text-foreground"
        >
          <h2 className="text-2xl">
            {style} · {theme}
          </h2>
          <Components />
        </section>
      ))}
    </main>
  );
}
