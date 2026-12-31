import type { Metadata } from "next";
import Link from "next/link";
import { textLink } from "@/components/layout/FormPage";
import { DetailsForm, PasswordForm, PhoneForm } from "@/features/account/SettingsForms";
import { requireMe } from "@/lib/api-server";
import { listCountries } from "@/lib/countries";

export const metadata: Metadata = { title: "Settings" };

export default async function SettingsPage() {
  const { user } = await requireMe("/account/settings");
  return (
    <div className="mx-auto w-full max-w-md px-4 py-12 md:py-16">
      <Link href="/account" className={textLink}>
        Back to my account
      </Link>
      <h1 className="mt-4 font-display text-4xl font-semibold text-green-900">Settings</h1>
      <Section id="details" title="Your details">
        <DetailsForm user={user} countries={listCountries()} />
      </Section>
      <Section id="phone" title="Phone">
        <PhoneForm user={user} />
      </Section>
      <Section id="password" title="Password">
        <PasswordForm />
      </Section>
      {user.mfa_enabled && (
        <Section id="two-step" title="Two-step login">
          <p>On. If you lose your phone, ask a KWELI administrator for help.</p>
        </Section>
      )}
    </div>
  );
}

function Section({ id, title, children }: { id: string; title: string; children: React.ReactNode }) {
  return (
    <section id={id} aria-labelledby={`${id}-title`} className="mt-10 scroll-mt-6 border-t border-green-900/20 pt-8">
      <h2 id={`${id}-title`} className="mb-5 text-xl font-semibold">
        {title}
      </h2>
      {children}
    </section>
  );
}
