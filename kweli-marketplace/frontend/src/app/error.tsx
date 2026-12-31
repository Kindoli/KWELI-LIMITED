"use client";

import { Button } from "@/components/ui/button";

/** Shown when a page fails. Next.js passes the error and a function that tries again. */
export default function ErrorPage({ error, retry }: { error: Error & { digest?: string }; retry: () => void }) {
  return (
    <main className="on-dark flex min-h-dvh flex-col items-start justify-center gap-5 bg-green-900 px-6 text-white md:px-20">
      <h1 className="font-display text-4xl font-semibold md:text-6xl">Something went wrong on our side.</h1>
      <p className="text-lg text-white/85">Please try again. If it keeps happening, come back in a few minutes.</p>
      {error.digest && <p className="text-sm text-white/80">Error number: {error.digest}</p>}
      <Button onClick={retry}>Try again</Button>
    </main>
  );
}
