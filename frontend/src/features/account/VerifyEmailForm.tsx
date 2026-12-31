"use client";

import Link from "next/link";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { FormMessage } from "@/components/ui/form-message";
import { send } from "@/lib/api-client";
import { forgetToken, tokenFromLink } from "@/lib/navigation";
import { useForm } from "@/lib/use-form";
import { BadLink } from "./PasswordResetForms";

/** A button, not automatic: some email apps open every link to scan it, which would use the link up. */
export function VerifyEmailForm() {
  const [done, setDone] = useState(false);
  const { formProps, busy, problem, success } = useForm(async () => {
    await send("POST", "/auth/verify-email", { token: tokenFromLink() });
    forgetToken();
    setDone(true);
    return "Thank you. Your email address is confirmed.";
  });
  const badLink = problem && (problem.code === "invalid_token" || "token" in problem.fields);
  return (
    <form {...formProps} className="grid gap-5">
      {badLink ? <BadLink what="a new link in your account" href="/account" /> : <FormMessage problem={problem} success={success} />}
      {done ? (
        <Button asChild>
          <Link href="/account">Go to my account</Link>
        </Button>
      ) : (
        <Button disabled={busy}>{busy ? "Confirming" : "Confirm my email"}</Button>
      )}
    </form>
  );
}
