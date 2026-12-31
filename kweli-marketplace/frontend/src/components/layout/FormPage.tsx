import type { ReactNode } from "react";

/** A narrow, centred page for one form. */
export function FormPage({ title, intro, children }: { title: string; intro?: ReactNode; children: ReactNode }) {
  return (
    <div className="mx-auto w-full max-w-md px-4 py-12 md:py-16">
      <h1 className="font-display text-4xl font-semibold text-balance text-green-900">{title}</h1>
      {intro && <div className="mt-3 leading-relaxed text-ink-600">{intro}</div>}
      <div className="mt-8">{children}</div>
    </div>
  );
}

export const textLink = "font-semibold text-bronze-700 underline underline-offset-2 hover:text-green-900";
