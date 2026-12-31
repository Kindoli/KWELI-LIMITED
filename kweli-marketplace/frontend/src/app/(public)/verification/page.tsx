import type { Metadata } from "next";
import { PageIntro } from "@/components/layout/PageIntro";
import { LIMITATION_TEXT, statuses } from "@/features/verification/statuses";

export const metadata: Metadata = { alternates: { canonical: "/verification" },
  title: "Verification and trust",
  description: "What each KWELI status means, how long it lasts, and what it does not prove.",
};

const beforePaying = [
  "Appoint your own advocate, not one suggested by the seller.",
  "Ask for a new registry search close to the day you sign.",
  "Ask a registered surveyor to confirm the boundaries.",
  "Visit, or send someone you trust, and ask neighbours about disputes.",
  "Ask who lives on or uses the land, and whether family consent is needed.",
  "Do not pay a deposit because someone says you must hurry.",
];

export default function VerificationPage() {
  return (
    <>
      <PageIntro title="What our checks mean, and what they do not">
        <p>{LIMITATION_TEXT}</p>
      </PageIntro>
      <div className="mx-auto max-w-7xl px-4 py-14 md:px-8 md:py-20">
        <div className="space-y-12">
          {statuses.map((status) => (
            <section key={status.code} className="grid gap-4 border-t border-green-900/20 pt-6 lg:grid-cols-[1fr_2fr] lg:gap-12">
              <h2 className="font-display text-3xl font-semibold text-green-900">{status.name}</h2>
              <dl className="grid gap-6 md:grid-cols-2">
                <div className="md:col-span-2">
                  <dt className="font-semibold">What it means</dt>
                  <dd className="mt-1 leading-relaxed">{status.means}</dd>
                </div>
                <div>
                  <dt className="font-semibold">What it does not mean</dt>
                  <dd className="mt-1 leading-relaxed">{status.doesNotMean}</dd>
                </div>
                <div>
                  <dt className="font-semibold">How long it lasts</dt>
                  <dd className="mt-1 leading-relaxed">{status.valid}</dd>
                </div>
              </dl>
            </section>
          ))}
        </div>
        <section className="mt-16 rounded border border-green-900/15 bg-white p-6 md:p-10">
          <h2 className="font-display text-3xl font-semibold text-green-900">Before you pay</h2>
          <ul className="mt-5 list-disc space-y-3 pl-5 leading-relaxed">
            {beforePaying.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </section>
      </div>
    </>
  );
}
