"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import { ApiError } from "./api-client";
import { goTo } from "./navigation";

/** When the login has ended, open the login page and come back here afterwards. */
function sentToLogin(error: ApiError): boolean {
  const page = { not_authenticated: "/login", mfa_required: "/mfa" }[error.code];
  if (page) goTo(`${page}?next=${encodeURIComponent(window.location.pathname + window.location.search)}`);
  return page !== undefined;
}

type Result = { problem?: ApiError; success?: string };

/**
 * What every form shares: it blocks double clicks, shows problems beside their fields, and moves the
 * keyboard to the first one. `action` may return a sentence to show when it succeeds.
 */
export function useForm(action: (data: FormData, form: HTMLFormElement) => Promise<string | void>) {
  const form = useRef<HTMLFormElement>(null);
  const [busy, setBusy] = useState(false);
  const [{ problem, success }, setResult] = useState<Result>({});

  // An effect runs after React has updated the page, so the message is there to receive the keyboard.
  useEffect(() => {
    if (!problem) return;
    form.current?.querySelector<HTMLElement>('[aria-invalid="true"], [data-invalid="true"], [data-form-problem]')?.focus();
  }, [problem]);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy) return;
    const current = event.currentTarget;
    // With the button included, one form can have two buttons that mean different things
    const submitter = (event.nativeEvent as SubmitEvent).submitter;
    setBusy(true);
    setResult({});
    try {
      setResult({ success: (await action(new FormData(current, submitter), current)) || undefined });
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      if (!sentToLogin(error)) setResult({ problem: error });
    } finally {
      setBusy(false);
    }
  }

  // method="post" matters only if someone submits before the page's scripts load. Without it the
  // browser would put the password in the address.
  return { formProps: { ref: form, onSubmit, noValidate: true, method: "post" as const }, busy, problem, success };
}

export type FormState = Pick<ReturnType<typeof useForm>, "busy" | "problem" | "success">;

/** The same for a single button, such as "Delete". `run` tells whether it worked. */
export function useAction() {
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<ApiError>();

  async function run(action: () => Promise<unknown>): Promise<boolean> {
    if (busy) return false;
    setBusy(true);
    setProblem(undefined);
    try {
      await action();
      return true;
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      if (!sentToLogin(error)) setProblem(error);
      return false;
    } finally {
      setBusy(false);
    }
  }
  return { run, busy, problem };
}
