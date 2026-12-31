import type { Metadata } from "next";
import Link from "next/link";
import { PageIntro } from "@/components/layout/PageIntro";
import { Button } from "@/components/ui/button";

export const metadata: Metadata = { alternates: { canonical: "/how-it-works" },
  title: "How it works",
  description: "The steps for buying and selling land and homes through KWELI.",
};

const buying = [
  ["Find a property", "Search by place, price and size. Every listing shows its current checks and their dates."],
  ["Read the check record", "See what was looked at and what the check does not prove."],
  ["Send an enquiry", "You receive a reference number. KWELI contacts you, then introduces you to the seller."],
  ["See it", "Visit in person, join a video viewing, or send someone you trust."],
  ["Use your own advocate and surveyor", "Ask them to confirm ownership and boundaries before you pay anything."],
  ["Complete the sale", "You and the seller sign and pay each other directly. KWELI does not hold the purchase money."],
] as const;

const selling = [
  ["Create a seller account", "Confirm your email and telephone, and tell us if you are an owner, agent, agency or developer."],
  ["Send your documents", "We check your identity or business. Your documents stay private."],
  ["Agree the commission", "You sign an agreement before your listing goes live. Commission is due only when a sale completes as agreed."],
  ["Prepare your listing", "Add facts, at least five photographs and the property's documents."],
  ["We review it", "We publish it, or tell you exactly what to change."],
  ["Meet serious buyers", "We speak to each buyer first, then introduce you."],
] as const;

function Steps({ id, title, steps }: { id: string; title: string; steps: readonly (readonly [string, string])[] }) {
  return (
    <section id={id} className="scroll-mt-6">
      <h2 className="font-display text-3xl font-semibold text-green-900 md:text-4xl">{title}</h2>
      <ol className="mt-6">
        {steps.map(([name, text], index) => (
          <li key={name} className="grid grid-cols-[2.5rem_1fr] border-t border-green-900/15 py-5">
            <span aria-hidden className="font-display text-2xl font-semibold leading-tight text-bronze-700 lining-nums">
              {index + 1}
            </span>
            <div>
              <h3 className="text-lg font-semibold">{name}</h3>
              <p className="mt-1 leading-relaxed text-ink-600">{text}</p>
            </div>
          </li>
        ))}
      </ol>
    </section>
  );
}

export default function HowItWorksPage() {
  return (
    <>
      <PageIntro title="How KWELI works">
        <p>Clear steps for both sides, and a person you can reach.</p>
        <p className="on-dark mt-6 flex flex-wrap gap-3">
          <Button asChild variant="outlineOnDark">
            <a href="#buying">I am buying</a>
          </Button>
          <Button asChild variant="outlineOnDark">
            <a href="#selling">I am selling</a>
          </Button>
        </p>
      </PageIntro>
      <div className="mx-auto grid max-w-7xl gap-14 px-4 py-14 md:px-8 md:py-20 lg:grid-cols-2">
        <Steps id="buying" title="Buying" steps={buying} />
        <Steps id="selling" title="Selling" steps={selling} />
      </div>
      <div className="mx-auto max-w-7xl px-4 pb-20 md:px-8">
        <Button asChild variant="secondary">
          <Link href="/verification">See what our checks mean</Link>
        </Button>
      </div>
    </>
  );
}
