import type { Metadata } from "next";
import { PageIntro } from "@/components/layout/PageIntro";

export const metadata: Metadata = { alternates: { canonical: "/about" },
  title: "About",
  description: "KWELI is a marketplace for land and homes in Uganda that shows what was checked, by whom and when.",
};

export default function AboutPage() {
  return (
    <>
      <PageIntro title="Buying property should not need courage.">
        <p>Kweli means truth in Swahili. It is also the standard we want every listing to meet.</p>
      </PageIntro>
      <div className="mx-auto grid max-w-7xl gap-12 px-4 py-14 md:grid-cols-2 md:px-8 md:py-20">
        <section>
          <h2 className="font-display text-3xl font-semibold text-green-900">What we do</h2>
          <ul className="mt-5 space-y-4 leading-relaxed">
            <li>We bring together people selling land and homes in Uganda with people looking to buy.</li>
            <li>We review every listing before it is published.</li>
            <li>We show what was checked, by whom and when, and say plainly what a check does not prove.</li>
            <li>We introduce buyers to sellers and stay in touch until the sale is finished or ends.</li>
          </ul>
        </section>
        <section>
          <h2 className="font-display text-3xl font-semibold text-green-900">What we do not do</h2>
          <ul className="mt-5 space-y-4 leading-relaxed">
            <li>We do not own the properties shown on this website.</li>
            <li>We do not hold the money used to buy a property. Buyers and sellers pay each other directly.</li>
            <li>We do not guarantee ownership, and we do not replace your advocate or surveyor.</li>
            <li>We do not sell checks. Paying for a featured place never changes a verification status.</li>
          </ul>
        </section>
      </div>
    </>
  );
}
