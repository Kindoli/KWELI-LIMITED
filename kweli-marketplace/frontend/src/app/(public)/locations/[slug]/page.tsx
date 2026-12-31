import type { Metadata } from "next";
import Link from "next/link";
import { cache } from "react";
import { Breadcrumbs } from "@/components/layout/Breadcrumbs";
import { PageIntro } from "@/components/layout/PageIntro";
import { parseFilters } from "@/features/search/filters";
import { listMetadata } from "@/features/search/metadata";
import { SearchResults } from "@/features/search/SearchResults";
import { getLocation, getPlaces } from "@/lib/api-server";

type Props = PageProps<"/locations/[slug]">;

const findPlace = cache(getLocation);

export async function generateMetadata({ params, searchParams }: Props): Promise<Metadata> {
  const { location, listing_count } = await findPlace((await params).slug);
  const texts = listMetadata(`/locations/${location.slug}`, parseFilters(await searchParams), {
    title: `Land and Homes for Sale in ${location.name}`,
    description: `${count(listing_count)} in ${location.name}, ${location.district}. Compare prices, tenure and checks.`,
  });
  // A nearly empty page disappoints people who arrive from a search engine
  return listing_count < 3 ? { ...texts, robots: { index: false, follow: true } } : texts;
}

const count = (listings: number) => (listings === 1 ? "1 property" : `${listings.toLocaleString("en-GB")} properties`);

export default async function PlacePage({ params, searchParams }: Props) {
  const { slug } = await params;
  const [{ location, listing_count }, places] = await Promise.all([findPlace(slug), getPlaces()]);
  const filters = parseFilters({ ...(await searchParams), location: undefined, district: undefined, place: undefined });
  const nearby = places.filter((place) => place.district === location.district && place.slug !== slug && place.listing_count > 0);
  return (
    <>
      <PageIntro title={`Land and homes in ${location.name}`}>
        <Breadcrumbs steps={[{ name: "Land and homes", href: "/properties" }]} />
        <p>
          {count(listing_count)} for sale in {location.name}, {location.district}.
        </p>
        {location.intro_text && <p className="mt-3">{location.intro_text}</p>}
      </PageIntro>
      <SearchResults base={`/locations/${slug}`} filters={filters} fixed={{ location: [slug] }} />
      {nearby.length > 0 && (
        <section className="mx-auto w-full max-w-7xl px-4 pb-14 md:px-8">
          <h2 className="font-display text-3xl font-semibold text-green-900">Also in {location.district}</h2>
          <ul className="mt-5 flex flex-wrap gap-3">
            {nearby.map((place) => (
              <li key={place.slug}>
                <Link href={`/locations/${place.slug}`} className="inline-flex min-h-11 items-center rounded border border-green-900/30 bg-white px-4 hover:border-green-900">
                  {place.name} ({place.listing_count.toLocaleString("en-GB")})
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}
