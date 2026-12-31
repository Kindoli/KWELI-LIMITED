"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { textLink } from "@/components/layout/FormPage";
import { Button } from "@/components/ui/button";
import { CheckboxField, ChoiceField, Field, PasswordField } from "@/components/ui/field";
import { FormMessage } from "@/components/ui/form-message";
import { ApiError, send } from "@/lib/api-client";
import type { Country } from "@/lib/countries";
import { useForm } from "@/lib/use-form";
import { CountryField } from "./CountryField";
import { passwordHint } from "./password-hint";

type Props = { countries: Country[]; termsVersion: string; privacyVersion: string; wantsToSell?: boolean };

const intents = [
  { value: "buy", label: "Buy land or a home" },
  { value: "sell", label: "Sell land or a home", hint: "You can still buy with the same account." },
];

export function RegisterForm({ countries, termsVersion, privacyVersion, wantsToSell = false }: Props) {
  const [intent, setIntent] = useState(wantsToSell ? "sell" : "buy");
  const [sentTo, setSentTo] = useState("");
  const { formProps, busy, problem, success } = useForm(async (data) => {
    const missing: Record<string, string> = {};
    if (!data.get("terms")) missing.terms = "Please accept the terms to create an account.";
    if (!data.get("privacy")) missing.privacy = "Please accept the privacy notice to create an account.";
    if (Object.keys(missing).length) throw new ApiError(0, "missing", "Please check the form.", missing);

    const email = String(data.get("email"));
    await send("POST", "/auth/register", {
      full_name: data.get("full_name"),
      email,
      password: data.get("password"),
      country_code: data.get("country_code") || null,
      accept_terms_version: termsVersion,
      accept_privacy_version: privacyVersion,
      marketing: data.get("marketing") === "on",
      wants_to_sell: intent === "sell",
    });
    setSentTo(email);
  });

  if (sentTo) return <CheckYourEmail address={sentTo} />;
  const fields = problem?.fields;
  return (
    <form {...formProps} className="grid gap-5">
      <FormMessage problem={problem} success={success} />
      <ChoiceField legend="I want to" name="intent" choices={intents} value={intent} onChange={setIntent} />
      <Field label="Full name" name="full_name" autoComplete="name" error={fields?.full_name} />
      <Field label="Email" name="email" type="email" autoComplete="email" error={fields?.email} />
      <PasswordField label="Password" name="password" autoComplete="new-password" hint={passwordHint} error={fields?.password} />
      <CountryField countries={countries} error={fields?.country_code} />
      <div className="grid gap-1">
        <CheckboxField
          name="terms"
          error={fields?.terms}
          label={
            <>
              I accept the{" "}
              <Link href="/terms" target="_blank" className={textLink}>
                terms
              </Link>
              .
            </>
          }
        />
        <CheckboxField
          name="privacy"
          error={fields?.privacy}
          label={
            <>
              I accept the{" "}
              <Link href="/privacy" target="_blank" className={textLink}>
                privacy notice
              </Link>
              .
            </>
          }
        />
        <CheckboxField name="marketing" label="Send me news and new listings by email. This is optional." />
      </div>
      <Button disabled={busy}>{busy ? "Creating account" : "Create account"}</Button>
      <p className="text-sm">
        Already have an account?{" "}
        <Link href="/login" className={textLink}>
          Log in
        </Link>
      </p>
    </form>
  );
}

function CheckYourEmail({ address }: { address: string }) {
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => heading.current?.focus(), []); // the form has gone, so move the keyboard here
  return (
    <div className="grid gap-4 leading-relaxed">
      <h2 ref={heading} tabIndex={-1} className="text-xl font-semibold outline-none">
        Check your email
      </h2>
      <p>
        We sent a message to <strong className="break-all">{address}</strong>. Open the link in it to confirm your address. The link works
        for 24 hours.
      </p>
      <p>
        Nothing after a few minutes? Look in your spam folder, or{" "}
        <Link href="/login" className={textLink}>
          log in
        </Link>{" "}
        and ask for a new link.
      </p>
    </div>
  );
}
