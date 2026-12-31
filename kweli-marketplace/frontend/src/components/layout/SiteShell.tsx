import type { ReactNode } from "react";
import { Footer } from "./Footer";
import { Header } from "./Header";
import { PreviewNotice } from "./PreviewNotice";

/** The frame around every public page. */
export function SiteShell({ children }: { children: ReactNode }) {
  return (
    <div className="flex min-h-dvh flex-col">
      <a
        href="#content"
        className="sr-only z-50 bg-white px-4 py-3 font-semibold text-green-950 focus:not-sr-only focus:fixed focus:left-4 focus:top-4"
      >
        Skip to the main content
      </a>
      <PreviewNotice />
      <Header />
      <main id="content" tabIndex={-1} className="grow outline-none">
        {children}
      </main>
      <Footer />
    </div>
  );
}
