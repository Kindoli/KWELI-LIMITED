"use client";

import { QRCodeSVG } from "qrcode.react";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Field } from "@/components/ui/field";
import { FormMessage } from "@/components/ui/form-message";
import { send, type MfaSetup } from "@/lib/api-client";
import { goTo } from "@/lib/navigation";
import { useForm } from "@/lib/use-form";
import { LogOutButton } from "./LogOutButton";

export function MfaForm({ next, needsSetup }: { next: string; needsSetup: boolean }) {
  const [key, setKey] = useState<MfaSetup>();
  const setup = useForm(async () => setKey(await send<MfaSetup>("POST", "/auth/mfa/setup")));
  const verify = useForm(async (data) => {
    await send("POST", "/auth/mfa/verify", { code: String(data.get("code")).replace(/\s/g, "") });
    goTo(next);
  });

  return (
    <div className="grid gap-8">
      {key && (
        <ol className="grid list-decimal gap-4 pl-5 leading-relaxed">
          <li>Install an authenticator app on your phone, such as Microsoft Authenticator or Google Authenticator.</li>
          <li>
            In the app, add an account and scan this picture.
            <QRCodeSVG value={key.otpauth_uri} size={200} marginSize={4} title="Code to scan with the authenticator app" className="mt-3" />
          </li>
          <li>
            If you cannot scan it, type this key into the app instead:
            <code className="mt-1 block break-all font-mono text-sm font-semibold">{key.secret.match(/.{1,4}/g)?.join(" ")}</code>
          </li>
          <li>Type the 6 numbers that the app shows.</li>
        </ol>
      )}

      {(key || !needsSetup) && (
        <form {...verify.formProps} className="grid gap-5">
          <FormMessage {...verify} />
          <Field
            label="6-digit code"
            hint="From your authenticator app. It changes every 30 seconds."
            name="code"
            inputMode="numeric"
            autoComplete="one-time-code"
            maxLength={7}
            className="max-w-40 text-lg tracking-widest"
            error={verify.problem?.fields.code}
          />
          <Button disabled={verify.busy}>{verify.busy ? "Checking" : "Continue"}</Button>
        </form>
      )}

      {!key && (
        <form {...setup.formProps} className="grid gap-3">
          <FormMessage {...setup} />
          <Button variant={needsSetup ? "primary" : "outline"} disabled={setup.busy}>
            {needsSetup ? "Start set-up" : "I have not set this up yet"}
          </Button>
        </form>
      )}
      <LogOutButton />
    </div>
  );
}
