import type { Metadata } from "next";
import { FormPage } from "@/components/layout/FormPage";
import { VerifyEmailForm } from "@/features/account/VerifyEmailForm";

export const metadata: Metadata = { title: "Confirm your email" };

export default function VerifyEmailPage() {
  return (
    <FormPage title="Confirm your email" intro="Press the button to confirm that this email address is yours.">
      <VerifyEmailForm />
    </FormPage>
  );
}
