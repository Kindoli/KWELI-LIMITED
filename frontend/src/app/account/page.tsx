import type { Metadata } from "next";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { LogOutButton } from "@/features/account/LogOutButton";
import { ResendEmailButton } from "@/features/account/ResendEmailButton";
import { requireMe } from "@/lib/api-server";

export const metadata: Metadata = { title: "My account" };

export default async function AccountPage() {
  const { user, sellers } = await requireMe("/account");
  return (
    <div className="mx-auto w-full max-w-3xl px-4 py-12 md:px-8 md:py-16">
      <h1 className="font-display text-4xl font-semibold text-balance break-words text-green-900">Hello, {user.full_name}</h1>
      <p className="mt-2 break-all text-ink-600">{user.email}</p>

      <div className="mt-8 grid gap-4">
        {!user.email_verified && (
          <Reminder title="Confirm your email address">
            <p>Open the link we sent you. It works for 24 hours.</p>
            <ResendEmailButton />
          </Reminder>
        )}
        {!user.phone_verified && (
          <Reminder title="Confirm your phone number">
            <p>You will need this before you can sell. Buyers do not have to.</p>
            <Button asChild variant="outline">
              <Link href="/account/settings#phone">Add my number</Link>
            </Button>
          </Reminder>
        )}
      </div>

      {(user.wants_to_sell || sellers.length > 0) && (
        <section className="mt-8 grid justify-items-start gap-3 rounded border border-green-900/20 bg-white p-5">
          <h2 className="text-lg font-semibold">Selling</h2>
          <p>{sellers.length > 0 ? `You sell as ${sellers.map((seller) => seller.display_name).join(", ")}.` : "Set up your seller profile to list a property."}</p>
          <Button asChild>
            <Link href="/seller">{sellers.length > 0 ? "My listings" : "Set up selling"}</Link>
          </Button>
        </section>
      )}

      <p className="mt-8 leading-relaxed">Saved properties, enquiries and viewings will appear here when listings open.</p>
      <div className="mt-8 flex flex-wrap gap-3">
        <Button asChild variant="secondary">
          <Link href="/account/settings">Settings</Link>
        </Button>
        <LogOutButton />
      </div>
    </div>
  );
}

function Reminder({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="grid justify-items-start gap-3 rounded border border-gold-500 bg-white p-5">
      <h2 className="text-lg font-semibold">{title}</h2>
      {children}
    </section>
  );
}
