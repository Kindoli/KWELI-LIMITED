import type { ReactNode } from "react";

/** The green heading area at the top of information pages. */
export function PageIntro({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className="on-dark bg-green-900 text-white">
      <div className="mx-auto max-w-7xl px-4 py-14 md:px-8 md:py-20">
        <h1 className="max-w-3xl font-display text-4xl font-semibold text-balance md:text-6xl">{title}</h1>
        {children && <div className="mt-5 max-w-2xl text-lg leading-relaxed text-white/85">{children}</div>}
      </div>
    </div>
  );
}
