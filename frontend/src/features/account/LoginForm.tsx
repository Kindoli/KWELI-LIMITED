"use client";

import Link from "next/link";
import { useEffect } from "react";
import { textLink } from "@/components/layout/FormPage";
import { Button } from "@/components/ui/button";
import { Field, PasswordField } from "@/components/ui/field";
import { FormMessage } from "@/components/ui/form-message";
import { send, type LoginResult } from "@/lib/api-client";
import { goTo } from "@/lib/navigation";
import { useForm } from "@/lib/use-form";

export function LoginForm({ next }: { next?: string }) {
  // This page appears only to people who are logged out, so remove an old "My account" hint.
  useEffect(() => {
    document.cookie = "kweli_signed_in=; Max-Age=0; Path=/";
  }, []);

  const { formProps, busy, problem, success } = useForm(async (data) => {
    const { user, mfa_required } = await send<LoginResult>("POST", "/auth/login", {
      email: data.get("email"),
      password: data.get("password"),
    });
    const page = next ?? (user.wants_to_sell ? "/seller" : "/account");
    if (!mfa_required) return goTo(page);
    goTo(`/mfa?${user.mfa_enabled ? "" : "setup=1&"}next=${encodeURIComponent(page)}`);
  });

  return (
    <form {...formProps} className="grid gap-5">
      <FormMessage problem={problem} success={success} />
      <Field label="Email" name="email" type="email" autoComplete="email" error={problem?.fields.email} />
      <PasswordField label="Password" name="password" autoComplete="current-password" error={problem?.fields.password} />
      <Button disabled={busy}>{busy ? "Logging in" : "Log in"}</Button>
      <p className="text-sm">
        <Link href="/forgot-password" className={textLink}>
          I forgot my password
        </Link>
      </p>
      <p className="text-sm">
        New to KWELI?{" "}
        <Link href="/register" className={textLink}>
          Create an account
        </Link>
      </p>
    </form>
  );
}
