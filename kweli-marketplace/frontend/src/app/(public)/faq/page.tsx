import type { Metadata } from "next";
import { JsonLd } from "@/components/layout/JsonLd";
import { PageIntro } from "@/components/layout/PageIntro";

export const metadata: Metadata = { alternates: { canonical: "/faq" }, title: "Questions and answers" };

const groups = [
  {
    title: "Buying",
    items: [
      ["Do I pay KWELI anything?", "No. Searching and enquiring are free. The seller pays KWELI's commission."],
      ["Does KWELI guarantee that the seller owns the property?", "No. We show what was checked and when. Your own advocate should confirm ownership before you pay."],
      ["I live outside Uganda. Can I still view a property?", "Yes. You can ask for a video viewing, or name someone you trust to visit for you."],
      ["Do I pay for the property through KWELI?", "No. You and the seller pay each other directly. KWELI does not hold purchase money."],
    ],
  },
  {
    title: "Selling",
    items: [
      ["What does a listing cost?", "Listing is free. You agree a commission with KWELI in writing before the listing goes live."],
      ["Who can see my documents?", "Only you, KWELI's reviewers, and a professional we assign to check your property. They are never public."],
      ["Can I pay to be verified?", "No. You can pay to be featured, which changes where a listing appears. It never changes a verification status."],
    ],
  },
  {
    title: "Checks",
    items: [
      ["Why do checks expire?", "A registry search or a visit describes one day. Things can change, so we remove a status when its period ends."],
      ["What should I do if a listing looks wrong?", "Every listing will have a Report button. We look at fraud reports first."],
    ],
  },
] as const;

export default function FaqPage() {
  return (
    <>
      <PageIntro title="Questions and answers" />
      <JsonLd
        data={{
          "@type": "FAQPage",
          mainEntity: groups.flatMap((group) =>
            group.items.map(([name, text]) => ({ "@type": "Question", name, acceptedAnswer: { "@type": "Answer", text } })),
          ),
        }}
      />
      <div className="mx-auto max-w-4xl space-y-12 px-4 py-14 md:px-8 md:py-20">
        {groups.map((group) => (
          <section key={group.title}>
            <h2 className="font-display text-3xl font-semibold text-green-900">{group.title}</h2>
            <div className="mt-4 border-b border-green-900/15">
              {group.items.map(([question, answer]) => (
                <details key={question} className="group border-t border-green-900/15">
                  <summary className="flex min-h-14 cursor-pointer list-none items-center justify-between gap-4 py-3 text-lg font-medium">
                    {question}
                    <span aria-hidden className="text-2xl leading-none text-bronze-700 group-open:rotate-45">
                      +
                    </span>
                  </summary>
                  <p className="pb-5 pr-10 leading-relaxed">{answer}</p>
                </details>
              ))}
            </div>
          </section>
        ))}
      </div>
    </>
  );
}
