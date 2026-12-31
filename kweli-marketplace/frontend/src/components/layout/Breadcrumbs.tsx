import Link from "next/link";
import { siteUrl } from "@/lib/site";
import { JsonLd } from "./JsonLd";

type Step = { name: string; href: string };

/** The way back, from the homepage to the page above this one. */
export function Breadcrumbs({ steps }: { steps: Step[] }) {
  const all = [{ name: "Home", href: "/" }, ...steps];
  return (
    <nav aria-label="Breadcrumb">
      <ol className="flex flex-wrap items-center gap-x-2 text-sm">
        {all.map((step, index) => (
          <li key={step.href} className="flex items-center gap-2">
            {index > 0 && <span aria-hidden>/</span>}
            <Link href={step.href} className="inline-flex min-h-11 items-center underline underline-offset-2">
              {step.name}
            </Link>
          </li>
        ))}
      </ol>
      <JsonLd
        data={{
          "@type": "BreadcrumbList",
          itemListElement: all.map((step, index) => ({
            "@type": "ListItem",
            position: index + 1,
            name: step.name,
            item: new URL(step.href, siteUrl()).href,
          })),
        }}
      />
    </nav>
  );
}
