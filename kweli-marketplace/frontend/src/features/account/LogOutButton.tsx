"use client";

import { Button } from "@/components/ui/button";
import { FormMessage } from "@/components/ui/form-message";
import { send } from "@/lib/api-client";
import { goTo } from "@/lib/navigation";
import { useForm } from "@/lib/use-form";

export function LogOutButton() {
  const { formProps, busy, problem, success } = useForm(async () => {
    await send("POST", "/auth/logout");
    goTo("/");
  });
  return (
    <form {...formProps} className="grid justify-items-start gap-3">
      <FormMessage problem={problem} success={success} />
      <Button variant="outline" disabled={busy}>
        {busy ? "Logging out" : "Log out"}
      </Button>
    </form>
  );
}
