"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Field, PasswordField } from "@/components/ui/field";
import { FormMessage } from "@/components/ui/form-message";
import { send, type User } from "@/lib/api-client";
import type { Country } from "@/lib/countries";
import { useForm } from "@/lib/use-form";
import { CountryField } from "./CountryField";
import { passwordHint } from "./password-hint";

export function DetailsForm({ user, countries }: { user: User; countries: Country[] }) {
  const router = useRouter();
  const { formProps, busy, problem, success } = useForm(async (data) => {
    await send("PATCH", "/users/me", { full_name: data.get("full_name"), country_code: data.get("country_code") || null });
    router.refresh(); // prepares the page again on the server, with the new details
    return "Saved.";
  });
  return (
    <form {...formProps} className="grid gap-5">
      <FormMessage problem={problem} success={success} />
      <Field label="Full name" name="full_name" autoComplete="name" defaultValue={user.full_name} error={problem?.fields.full_name} />
      <CountryField countries={countries} defaultValue={user.country_code ?? ""} error={problem?.fields.country_code} />
      <Button variant="secondary" disabled={busy} className="justify-self-start">
        {busy ? "Saving" : "Save details"}
      </Button>
    </form>
  );
}

export function PhoneForm({ user }: { user: User }) {
  const router = useRouter();
  const [codeSent, setCodeSent] = useState(false);
  const number = useForm(async (data) => {
    await send("POST", "/auth/phone/send-code", { phone: data.get("phone") });
    setCodeSent(true);
    router.refresh();
    return "We sent a code to this number. It works for 10 minutes.";
  });
  const code = useForm(async (data) => {
    await send("POST", "/auth/phone/verify", { code: data.get("code") });
    setCodeSent(false);
    router.refresh();
  });
  return (
    <div className="grid gap-6">
      {user.phone && !codeSent && (
        <p>
          {user.phone}, {user.phone_verified ? "confirmed" : "not confirmed yet"}.
        </p>
      )}
      <form {...number.formProps} className="grid gap-5">
        <FormMessage problem={number.problem} success={codeSent ? number.success : undefined} />
        <Field
          label="Phone number"
          hint="Start with + and the country code, as in +256 700 000000."
          name="phone"
          type="tel"
          autoComplete="tel"
          defaultValue={user.phone ?? ""}
          error={number.problem?.fields.phone}
        />
        <Button variant={codeSent ? "outline" : "secondary"} disabled={number.busy} className="justify-self-start">
          {number.busy ? "Sending" : codeSent ? "Send another code" : "Send me a code"}
        </Button>
      </form>
      {codeSent && (
        <form {...code.formProps} className="grid gap-5">
          <FormMessage problem={code.problem} success={code.success} />
          <Field
            label="6-digit code"
            name="code"
            inputMode="numeric"
            autoComplete="one-time-code"
            maxLength={6}
            className="max-w-40 text-lg tracking-widest"
            error={code.problem?.fields.code}
          />
          <Button variant="secondary" disabled={code.busy} className="justify-self-start">
            {code.busy ? "Checking" : "Confirm number"}
          </Button>
        </form>
      )}
    </div>
  );
}

export function PasswordForm() {
  const { formProps, busy, problem, success } = useForm(async (data, form) => {
    await send("POST", "/users/me/password", {
      current_password: data.get("current_password"),
      new_password: data.get("new_password"),
    });
    form.reset();
    return "Your password has changed. Other devices are logged out.";
  });
  return (
    <form {...formProps} className="grid gap-5">
      <FormMessage problem={problem} success={success} />
      <PasswordField
        label="Current password"
        name="current_password"
        autoComplete="current-password"
        error={problem?.fields.current_password}
      />
      <PasswordField
        label="New password"
        name="new_password"
        autoComplete="new-password"
        hint={passwordHint}
        error={problem?.fields.new_password}
      />
      <Button variant="secondary" disabled={busy} className="justify-self-start">
        {busy ? "Saving" : "Change password"}
      </Button>
    </form>
  );
}
