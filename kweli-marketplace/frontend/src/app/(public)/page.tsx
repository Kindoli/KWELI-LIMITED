import type { Metadata } from "next";
import Link from "next/link";
import { Emblem } from "@/components/brand/Logo";
import { JsonLd } from "@/components/layout/JsonLd";
import { Button } from "@/components/ui/button";
import { PropertyCard } from "@/features/properties/PropertyCard";
import type { PropertyCardData } from "@/features/properties/types";
import { SearchBar } from "@/features/search/SearchBar";
import { StatusDialog } from "@/features/verification/StatusDialog";
import { statuses } from "@/features/verification/statuses";
import { getFeatured, getLatest, getPlaces } from "@/lib/api-server";
import { sellLink, siteUrl } from "@/lib/site";

const container = "mx-auto max-w-7xl px-4 md:px-8";
const heading = "font-display text-3xl font-semibold md:text-4xl";

function ListingRow({ title, listings }: { title: string; listings: PropertyCardData[] }) {
  if (listings.length === 0) return null;
  return (
    <section className={`${container} pt-14 md:pt-20`}>
      <div className="flex items-baseline justify-between gap-4">
        <h2 className={`${heading} text-green-900`}>{title}</h2>
        <Link href="/properties" aria-label={`View all: ${title}`} className="inline-flex min-h-11 shrink-0 items-center font-semibold text-bronze-700 underline underline-offset-4">
          View all
        </Link>
      </div>
      <ul className="mt-6 grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {listings.map((property) => (
          <li key={property.id}>
            <PropertyCard property={property} />
          </li>
        ))}
      </ul>
    </section>
  );
}

/** If one part cannot be loaded, the page leaves it out and shows the rest. */
async function orNone<T>(load: Promise<T[]>): Promise<T[]> {
  return load.catch((error) => {
    console.error(error);
    return [];
  });
}

export const metadata: Metadata = { alternates: { canonical: "/" } };

export default async function HomePage() {
  const [featured, latest, places] = await Promise.all([orNone(getFeatured()), orNone(getLatest()), orNone(getPlaces())]);
  const popular = places.filter((place) => place.is_popular);
  return (
    <>
      <JsonLd data={{ "@type": "Organization", name: "KWELI", url: siteUrl(), logo: new URL("/icon.svg", siteUrl()).href }} />
      <JsonLd data={{ "@type": "WebSite", name: "KWELI", url: siteUrl() }} />
      {/* A later version can place a full-width property photograph behind this area. */}
      <section className="on-dark bg-green-950 text-white">
        <div className={`${container} grid items-center gap-x-12 gap-y-8 pb-14 pt-8 md:pb-20 lg:grid-cols-[1.15fr_1fr] lg:pt-14`}>
          <div>
            <h1 className="font-display text-5xl font-semibold leading-none text-balance md:text-7xl">
              Land and homes in Uganda. <em className="block pt-2 text-gold-500">Without Fear.</em>
            </h1>
            <p className="mt-5 max-w-lg text-lg leading-relaxed text-white/85">
              See what was checked, by whom, and when.
            </p>
          </div>
          <div className="hidden lg:block">
            <Emblem />
          </div>
          <div className="lg:col-span-2">
            <SearchBar />
          </div>
        </div>
      </section>

      <ListingRow title="Featured" listings={featured} />
      <ListingRow title="Recently listed" listings={latest} />

      {popular.length > 0 && (
        <section className={`${container} py-14 md:py-20`}>
          <h2 className={`${heading} text-green-900`}>Popular places</h2>
          <ul className="mt-6 flex flex-wrap gap-3">
            {popular.map((place) => (
              <li key={place.slug}>
                <Link href={`/locations/${place.slug}`} className="inline-flex min-h-11 items-center rounded border border-green-900/30 bg-white px-4 hover:border-green-900">
                  {place.name}
                  {place.listing_count > 0 && ` (${place.listing_count.toLocaleString("en-GB")})`}
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section className="on-dark bg-green-900 text-white">
        <div className={`${container} py-14 md:py-20`}>
          <h2 className={heading}>What &ldquo;checked&rdquo; means</h2>
          <p className="mt-3 max-w-2xl text-lg leading-relaxed text-white/85">
            Four separate statuses, each with a date and an end date. A check is not a guarantee of ownership.
          </p>
          <ul className="mt-8 grid gap-x-8 sm:grid-cols-2 lg:grid-cols-4">
            {statuses.map((status) => (
              <li key={status.code} className="flex flex-col items-start border-t border-champagne-300/40 py-5">
                <h3 className="font-semibold text-champagne-300">{status.name}</h3>
                <p className="mb-2 mt-2 leading-relaxed text-white/90">{status.short}</p>
                <div className="mt-auto">
                  <StatusDialog status={status} />
                </div>
              </li>
            ))}
          </ul>
          <Button asChild variant="outlineOnDark" className="mt-6">
            <Link href="/verification">Compare the four statuses</Link>
          </Button>
        </div>
      </section>

      <section className={`${container} flex flex-col items-start justify-between gap-6 py-14 md:flex-row md:items-center md:py-20`}>
        <div>
          <h2 className={`${heading} text-green-900`}>Selling land or a home?</h2>
          <p className="mt-2 text-lg text-ink-600">Listing is free. KWELI earns a commission when a sale completes.</p>
        </div>
        <Button asChild variant="secondary" className="min-h-12 shrink-0 px-8 text-base">
          <Link href={sellLink.href}>{sellLink.label}</Link>
        </Button>
      </section>
    </>
  );
}
