import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { FormPage } from "@/components/layout/FormPage";
import { RegisterForm } from "@/features/account/RegisterForm";
import { findMe, getReference } from "@/lib/api-server";
import { listCountries } from "@/lib/countries";

export const metadata: Metadata = { title: "Create an account" };

export default async function RegisterPage({ searchParams }: PageProps<"/register">) {
  const wantsToSell = (await searchParams).intent === "sell";
  const [me, reference] = await Promise.all([findMe(), getReference()]);
  if (me && me !== "code needed") redirect(wantsToSell ? "/seller" : "/account");
  return (
    <FormPage
      title="Create an account"
      intro="One account for buying and selling. Listing a property is free, and KWELI earns a commission when a sale completes."
    >
      <RegisterForm
        wantsToSell={wantsToSell}
        countries={listCountries()}
        termsVersion={reference.document_versions.terms}
        privacyVersion={reference.document_versions.privacy}
      />
    </FormPage>
  );
}
