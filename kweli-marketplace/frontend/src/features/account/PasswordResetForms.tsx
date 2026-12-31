"use client";

import Link from "next/link";
import { useState } from "react";
import { textLink } from "@/components/layout/FormPage";
import { Button } from "@/components/ui/button";
import { Field, PasswordField } from "@/components/ui/field";
import { FormMessage } from "@/components/ui/form-message";
import { send } from "@/lib/api-client";
import { forgetToken, tokenFromLink } from "@/lib/navigation";
import { useForm } from "@/lib/use-form";
import { passwordHint } from "./password-hint";

export function ForgotPasswordForm() {
  const { formProps, busy, problem, success } = useForm(async (data) => {
    await send("POST", "/auth/forgot-password", { email: data.get("email") });
    return "If this email has an account, we have sent it a link. The link works for 60 minutes.";
  });
  return (
    <form {...formProps} className="grid gap-5">
      <FormMessage problem={problem} success={success} />
      <Field label="Email" name="email" type="email" autoComplete="email" error={problem?.fields.email} />
      <Button disabled={busy}>{busy ? "Sending" : "Send me a link"}</Button>
      <p className="text-sm">
        <Link href="/login" className={textLink}>
          Back to log in
        </Link>
      </p>
    </form>
  );
}

export function ResetPasswordForm() {
  const [done, setDone] = useState(false);
  const { formProps, busy, problem, success } = useForm(async (data) => {
    await send("POST", "/auth/reset-password", { token: tokenFromLink(), new_password: data.get("new_password") });
    forgetToken();
    setDone(true);
    return "Your password has changed. You are logged out on every device.";
  });
  // Without a usable link in the address, the API refuses the token itself
  const badLink = problem && (problem.code === "invalid_token" || "token" in problem.fields);
  return (
    <form {...formProps} className="grid gap-5">
      {badLink ? <BadLink what="a new password" href="/forgot-password" /> : <FormMessage problem={problem} success={success} />}
      {!done && (
        <>
          <PasswordField
            label="New password"
            name="new_password"
            autoComplete="new-password"
            hint={passwordHint}
            error={problem?.fields.new_password}
          />
          <Button disabled={busy}>{busy ? "Saving" : "Save new password"}</Button>
        </>
      )}
      {done && (
        <Button asChild>
          <Link href="/login">Log in</Link>
        </Button>
      )}
    </form>
  );
}

/** One explanation for links that are old, already used, or cut short by an email app. */
export function BadLink({ what, href }: { what: string; href: string }) {
  return (
    <p role="alert" tabIndex={-1} data-form-problem className="rounded border border-danger-700 bg-white p-3 text-sm text-danger-700">
      This link does not work any more. It may be old, or already used.{" "}
      <Link href={href} className="font-semibold underline">
        Ask for {what}
      </Link>
      .
    </p>
  );
}
