import { PageIntro } from "./PageIntro";

/** Holds the place of a legal page until a lawyer has approved the real text. */
export function LegalDraft({ title, topics }: { title: string; topics: readonly string[] }) {
  return (
    <>
      <PageIntro title={title}>
        <p>This text is being prepared and will be approved by a lawyer before KWELI opens. Nothing here is in force.</p>
      </PageIntro>
      <div className="mx-auto max-w-4xl px-4 py-14 md:px-8 md:py-20">
        <h2 className="font-display text-3xl font-semibold text-green-900">What it will cover</h2>
        <ul className="mt-5 list-disc space-y-3 pl-5 leading-relaxed">
          {topics.map((topic) => (
            <li key={topic}>{topic}</li>
          ))}
        </ul>
      </div>
    </>
  );
}
