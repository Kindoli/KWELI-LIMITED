import type { Metadata } from "next";
import { FormPage } from "@/components/layout/FormPage";
import { ResetPasswordForm } from "@/features/account/PasswordResetForms";

export const metadata: Metadata = { title: "Choose a new password" };

export default function ResetPasswordPage() {
  return (
    <FormPage title="Choose a new password">
      <ResetPasswordForm />
    </FormPage>
  );
}
