import type { Metadata } from "next";
import { connection } from "next/server";
import { PageIntro } from "@/components/layout/PageIntro";
import { SiteShell } from "@/components/layout/SiteShell";
import { getSystemStatus } from "@/lib/health";

export const metadata: Metadata = { title: "System status" };

/** For development: shows whether the website can reach the API, and the API its database. */
export default async function StatusPage() {
  await connection(); // check on every visit, not once when the site is built
  const status = await getSystemStatus();
  return (
    <SiteShell>
      <PageIntro title="System status">
        <p>API: {status.api}</p>
        <p>Database: {status.database}</p>
      </PageIntro>
    </SiteShell>
  );
}
