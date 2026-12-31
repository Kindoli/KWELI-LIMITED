import Link from "next/link";
import { Button } from "@/components/ui/button";
import { PageIntro } from "./PageIntro";

/** An honest page for menu links whose feature belongs to a later phase. */
export function ComingSoon({ title, children }: { title: string; children: string }) {
  return (
    <>
      <PageIntro title={title}>
        <p>{children}</p>
      </PageIntro>
      <div className="mx-auto flex max-w-7xl flex-wrap gap-3 px-4 py-12 md:px-8">
        <Button asChild variant="secondary">
          <Link href="/verification">See what our checks mean</Link>
        </Button>
        <Button asChild variant="outline">
          <Link href="/">Back to the homepage</Link>
        </Button>
      </div>
    </>
  );
}
