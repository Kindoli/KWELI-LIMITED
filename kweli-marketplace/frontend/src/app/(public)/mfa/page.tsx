import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { FormPage } from "@/components/layout/FormPage";
import { MfaForm } from "@/features/account/MfaForm";
import { findMe } from "@/lib/api-server";
import { safeNext } from "@/lib/navigation";

export const metadata: Metadata = { title: "Two-step login" };

export default async function MfaPage({ searchParams }: PageProps<"/mfa">) {
  const { next, setup } = await searchParams;
  const me = await findMe();
  if (me === null) redirect("/login");
  if (me !== "code needed") redirect(safeNext(next));
  return (
    <FormPage title="Two-step login" intro="KWELI staff and partners need a code from their phone as well as a password.">
      <MfaForm next={safeNext(next)} needsSetup={setup === "1"} />
    </FormPage>
  );
}
