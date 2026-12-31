"use client";

import { useId, useState, type ComponentProps, type ReactNode } from "react";
import { cn } from "@/lib/cn";

type Extras = { label: ReactNode; hint?: string; error?: string };

const boxStyles =
  "min-h-11 w-full rounded border border-ink-600 bg-white px-3 text-base text-green-950 aria-[invalid=true]:border-2 aria-[invalid=true]:border-danger-700";

/** Connects the label, hint and problem to the box, so screen readers announce all of them. */
function useDescription({ hint, error }: Pick<Extras, "hint" | "error">) {
  const id = useId();
  const parts = [hint && `${id}-hint`, error && `${id}-error`].filter(Boolean);
  return {
    box: { id, "aria-describedby": parts.join(" ") || undefined, "aria-invalid": error ? true : undefined },
    hintLine: hint && (
      <p id={`${id}-hint`} className="text-sm text-ink-600">
        {hint}
      </p>
    ),
    errorLine: error && (
      <p id={`${id}-error`} className="text-sm font-semibold text-danger-700">
        {error}
      </p>
    ),
  };
}

export function Field({ label, hint, error, className, ...props }: Extras & ComponentProps<"input">) {
  const { box, hintLine, errorLine } = useDescription({ hint, error });
  return (
    <div className="grid gap-1.5">
      <label htmlFor={box.id} className="text-sm font-semibold">
        {label}
      </label>
      {hintLine}
      <input className={cn(boxStyles, className)} {...box} {...props} />
      {errorLine}
    </div>
  );
}

export function PasswordField({ label, hint, error, ...props }: Extras & ComponentProps<"input">) {
  const [visible, setVisible] = useState(false);
  const { box, hintLine, errorLine } = useDescription({ hint, error });
  return (
    <div className="grid gap-1.5">
      <label htmlFor={box.id} className="text-sm font-semibold">
        {label}
      </label>
      {hintLine}
      <div className="relative">
        <input className={cn(boxStyles, "pr-16")} {...box} {...props} type={visible ? "text" : "password"} />
        <button
          type="button"
          aria-pressed={visible}
          aria-label="Show password"
          onClick={() => setVisible(!visible)}
          className="absolute inset-y-0 right-0 min-w-14 px-3 text-sm font-semibold text-bronze-700"
        >
          {visible ? "Hide" : "Show"}
        </button>
      </div>
      {errorLine}
    </div>
  );
}

export function SelectField({ label, hint, error, children, ...props }: Extras & ComponentProps<"select">) {
  const { box, hintLine, errorLine } = useDescription({ hint, error });
  return (
    <div className="grid gap-1.5">
      <label htmlFor={box.id} className="text-sm font-semibold">
        {label}
      </label>
      {hintLine}
      <select className={boxStyles} {...box} {...props}>
        {children}
      </select>
      {errorLine}
    </div>
  );
}

export function TextAreaField({ label, hint, error, ...props }: Extras & ComponentProps<"textarea">) {
  const { box, hintLine, errorLine } = useDescription({ hint, error });
  return (
    <div className="grid gap-1.5">
      <label htmlFor={box.id} className="text-sm font-semibold">
        {label}
      </label>
      {hintLine}
      <textarea rows={4} className={cn(boxStyles, "py-2 leading-relaxed")} {...box} {...props} />
      {errorLine}
    </div>
  );
}

type Choice = { value: string; label: string; hint?: string };
type ChoiceProps = { legend: string; name: string; choices: readonly Choice[]; value: string; onChange: (value: string) => void };

/** Radio buttons. The parent keeps the choice, because it often decides which question comes next. */
export function ChoiceField({ legend, name, choices, value, onChange, hint, error }: ChoiceProps & Pick<Extras, "hint" | "error">) {
  const { box, hintLine, errorLine } = useDescription({ hint, error });
  return (
    <fieldset aria-describedby={box["aria-describedby"]} className="grid gap-1.5">
      <legend className="mb-1.5 text-sm font-semibold">{legend}</legend>
      {hintLine}
      {choices.map((choice) => (
        <label key={choice.value} className="flex min-h-11 items-start gap-3 py-2 text-sm leading-relaxed">
          <input
            type="radio"
            name={name}
            value={choice.value}
            checked={value === choice.value}
            onChange={() => onChange(choice.value)}
            data-invalid={box["aria-invalid"]}
            className="mt-0.5 size-5 shrink-0 accent-green-900"
          />
          <span>
            {choice.label}
            {choice.hint && <span className="block text-ink-600">{choice.hint}</span>}
          </span>
        </label>
      ))}
      {errorLine}
    </fieldset>
  );
}

export function CheckboxField({ label, hint, error, ...props }: Extras & ComponentProps<"input">) {
  const { box, hintLine, errorLine } = useDescription({ hint, error });
  return (
    <div className="grid gap-1">
      <div className="flex items-start gap-3 py-1.5">
        <input type="checkbox" className="mt-0.5 size-5 shrink-0 accent-green-900" {...box} {...props} />
        <label htmlFor={box.id} className="text-sm leading-relaxed">
          {label}
        </label>
      </div>
      {hintLine}
      {errorLine}
    </div>
  );
}
