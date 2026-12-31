import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";
import type { ReactNode } from "react";
import { FormPage } from "@/components/layout/FormPage";
import { Button } from "@/components/ui/button";
import { ResendEmailButton } from "@/features/account/ResendEmailButton";
import { PhoneForm } from "@/features/account/SettingsForms";
import { SellerForm } from "@/features/sellers/SellerForm";
import { requireMe } from "@/lib/api-server";

export const metadata: Metadata = { title: "Set up selling" };

/** The way from a new account to the first listing. Someone who has a seller profile goes on to their listings. */
export default async function SetUpPage() {
  const { user, sellers } = await requireMe("/seller");
  if (sellers.length > 0) redirect("/seller/listings");
  const isConfirmed = user.email_verified && user.phone_verified;
  return (
    <FormPage title="Set up selling" intro="Three steps, then you can add your property.">
      <ol className="grid gap-8">
        <Step number={1} title="Confirm your email address" isDone={user.email_verified}>
          <p>Open the link we sent to {user.email}, then come back to this page.</p>
          <div className="flex flex-wrap gap-3">
            <ResendEmailButton />
            <Button asChild variant="outline">
              <Link href="/seller">I have confirmed it</Link>
            </Button>
          </div>
        </Step>
        <Step number={2} title="Confirm your phone number" isDone={user.phone_verified}>
          <PhoneForm user={user} />
        </Step>
        <Step number={3} title="Create your seller profile" isDone={false}>
          {isConfirmed ? <SellerForm user={user} /> : <p className="text-ink-600">This opens when your email and phone are confirmed.</p>}
        </Step>
      </ol>
    </FormPage>
  );
}

function Step({ number, title, isDone, children }: { number: number; title: string; isDone: boolean; children: ReactNode }) {
  return (
    <li className="border-t border-green-900/20 pt-6">
      <h2 className="text-xl font-semibold">
        {number}. {title}
      </h2>
      <div className="mt-4 grid gap-4">{isDone ? <p>Done.</p> : children}</div>
    </li>
  );
}
