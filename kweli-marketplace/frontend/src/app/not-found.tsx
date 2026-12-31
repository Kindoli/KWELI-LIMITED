import type { Metadata } from "next";
import Link from "next/link";
import { PageIntro } from "@/components/layout/PageIntro";
import { SiteShell } from "@/components/layout/SiteShell";
import { Button } from "@/components/ui/button";

export const metadata: Metadata = { title: "Page not found" };

export default function NotFound() {
  return (
    <SiteShell>
      <PageIntro title="We could not find that page.">
        <p>The address may be wrong, or the page may have moved.</p>
        <Button asChild className="mt-6">
          <Link href="/">Go to the homepage</Link>
        </Button>
      </PageIntro>
    </SiteShell>
  );
}
