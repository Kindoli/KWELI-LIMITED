import type { Metadata } from "next";
import { FormPage } from "@/components/layout/FormPage";
import { ForgotPasswordForm } from "@/features/account/PasswordResetForms";

export const metadata: Metadata = { title: "Forgot password" };

export default function ForgotPasswordPage() {
  return (
    <FormPage title="Forgot your password?" intro="Type your email address. We will send you a link to choose a new one.">
      <ForgotPasswordForm />
    </FormPage>
  );
}
