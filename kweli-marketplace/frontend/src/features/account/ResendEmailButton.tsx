"use client";

import { Button } from "@/components/ui/button";
import { FormMessage } from "@/components/ui/form-message";
import { send } from "@/lib/api-client";
import { useForm } from "@/lib/use-form";

export function ResendEmailButton() {
  const { formProps, busy, problem, success } = useForm(async () => {
    await send("POST", "/auth/verify-email/resend");
    return "Sent. Older links have stopped working.";
  });
  return (
    <form {...formProps} className="grid justify-items-start gap-3">
      <FormMessage problem={problem} success={success} />
      <Button variant="outline" disabled={busy}>
        {busy ? "Sending" : "Send the link again"}
      </Button>
    </form>
  );
}
