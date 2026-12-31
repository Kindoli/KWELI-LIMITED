import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { FormPage } from "@/components/layout/FormPage";
import { LoginForm } from "@/features/account/LoginForm";
import { findMe } from "@/lib/api-server";
import { safeNext } from "@/lib/navigation";

export const metadata: Metadata = { title: "Log in" };

export default async function LoginPage({ searchParams }: PageProps<"/login">) {
  const { next: asked } = await searchParams;
  const next = asked === undefined ? undefined : safeNext(asked);
  const me = await findMe();
  if (me && me !== "code needed") redirect(next ?? "/account");
  return (
    <FormPage title="Log in">
      <LoginForm next={next} />
    </FormPage>
  );
}
