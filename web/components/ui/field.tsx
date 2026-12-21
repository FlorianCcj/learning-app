import { useId, type ComponentProps, type ReactNode } from "react";
import { Icon } from "./icon";

type Texts = {
  label: ReactNode;
  hint?: ReactNode;
  /** Dit quoi corriger. Annoncé avec le champ par les lecteurs d'écran. */
  error?: ReactNode;
  /** Libellé à gauche du champ, pour une barre de réglages. */
  inline?: boolean;
};

/** Ce que tout champ a en commun : un libellé, une aide et une erreur, reliés à lui. */
function useField({ label, hint, error, inline }: Texts) {
  const id = useId();
  const hintId = hint ? `${id}-hint` : undefined;
  const errorId = error ? `${id}-error` : undefined;
  return {
    control: {
      id,
      "aria-invalid": error ? true : undefined,
      "aria-describedby": [hintId, errorId].filter(Boolean).join(" ") || undefined,
      className: inline ? "field w-auto" : "field",
    },
    frame: (control: ReactNode) => (
      <div className={inline ? "flex items-center gap-2 text-sm" : "flex flex-col gap-1"}>
        <label htmlFor={id} className={inline ? "text-muted" : "font-semibold"}>
          {label}
        </label>
        {control}
        {hint && (
          <p id={hintId} className="text-sm text-muted">
            {hint}
          </p>
        )}
        {error && (
          <p id={errorId} className="text-sm font-semibold text-danger">
            <Icon name="warning" /> {error}
          </p>
        )}
      </div>
    ),
  };
}

// Le champ garde son propre identifiant et son apparence : un écran ne les change pas.
type Control<Tag extends "input" | "textarea" | "select"> = Texts &
  Omit<ComponentProps<Tag>, "id" | "className" | "aria-invalid" | "aria-describedby">;

export function TextField({ label, hint, error, inline, ...input }: Control<"input">) {
  const field = useField({ label, hint, error, inline });
  return field.frame(<input {...input} {...field.control} />);
}

export function TextAreaField({ label, hint, error, inline, ...area }: Control<"textarea">) {
  const field = useField({ label, hint, error, inline });
  return field.frame(<textarea rows={3} {...area} {...field.control} />);
}

export function SelectField({ label, hint, error, inline, ...select }: Control<"select">) {
  const field = useField({ label, hint, error, inline });
  return field.frame(<select {...select} {...field.control} />);
}

/** On peut aussi déposer un fichier dessus. */
export function FileField({ label, hint, error, inline, ...input }: Control<"input">) {
  const field = useField({ label, hint, error, inline });
  return field.frame(<input {...input} type="file" {...field.control} />);
}

/** La case et son texte forment une seule cible, assez grande pour un doigt. */
export function CheckboxField({
  label,
  ...input
}: { label: ReactNode } & Omit<ComponentProps<"input">, "type" | "className">) {
  return (
    <label className="flex min-h-11 items-center gap-3">
      <input {...input} type="checkbox" className="size-5 shrink-0 accent-primary" />
      {label}
    </label>
  );
}

type Choice<Value extends string> = {
  label: ReactNode;
  options: readonly { value: Value; label: ReactNode }[];
  value: Value;
  onChange: (value: Value) => void;
};

/** Un choix parmi peu de réponses, toutes visibles. */
export function ChoiceField<Value extends string>({
  label,
  options,
  value,
  onChange,
}: Choice<Value>) {
  const name = useId();
  return (
    <fieldset className="flex flex-col gap-1">
      <legend className="font-semibold">{label}</legend>
      <div className="flex flex-wrap gap-x-5">
        {options.map((option) => (
          <label key={option.value} className="flex min-h-11 items-center gap-2">
            <input
              type="radio"
              name={name}
              value={option.value}
              checked={option.value === value}
              onChange={() => onChange(option.value)}
              className="size-5 shrink-0 accent-primary"
            />
            {option.label}
          </label>
        ))}
      </div>
    </fieldset>
  );
}
