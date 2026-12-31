import type { Metadata } from "next";
import Link from "next/link";
import { permanentRedirect } from "next/navigation";
import { cache } from "react";
import { textLink } from "@/components/layout/FormPage";
import { Breadcrumbs } from "@/components/layout/Breadcrumbs";
import { JsonLd } from "@/components/layout/JsonLd";
import { PageIntro } from "@/components/layout/PageIntro";
import { Button } from "@/components/ui/button";
import { FactList } from "@/features/properties/FactList";
import { Gallery } from "@/features/properties/Gallery";
import { CONDITIONS, SELLER_CATEGORIES, TENURES } from "@/features/properties/labels";
import { plural, PropertyCard } from "@/features/properties/PropertyCard";
import { BadgeRow } from "@/features/verification/BadgeRow";
import { LIMITATION_TEXT } from "@/features/verification/statuses";
import type { PropertyDetail } from "@/lib/api-client";
import { getProperty, getSimilar } from "@/lib/api-server";
import { formatArea, formatDate, formatMoney } from "@/lib/format";
import { siteUrl } from "@/lib/site";

type Props = PageProps<"/property/[slug]">;

// The title and the page both need the listing. cache() asks the API only once for each visit.
const findProperty = cache(getProperty);

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const property = await findProperty((await params).slug);
  if (!property) return { title: "Property not available", robots: { index: false } };
  const description = summarise(property);
  const cover = property.images.find((image) => image.is_cover);
  return {
    title: `${property.title}, ${formatMoney(property.price, property.currency)}`,
    description,
    alternates: { canonical: `/property/${property.slug}` },
    openGraph: { title: property.title, description, images: cover && [cover.url_1600] },
  };
}

/** Leaves out the checks, because a search engine may show this text long after a check has expired. */
function summarise(property: PropertyDetail): string {
  const size = property.bedrooms
    ? plural(property.bedrooms, "bedroom")
    : property.land_size_sqm && property.land_size_unit && formatArea(property.land_size_sqm, property.land_size_unit);
  const place = [size || property.category_name, property.location_label].filter(Boolean).join(" in ");
  return [place, TENURES[property.tenure], `Reference ${property.reference}`].join(". ");
}

export default async function PropertyPage({ params }: Props) {
  const { slug } = await params;
  const property = await findProperty(slug);
  if (!property) return <NotAvailable />;
  if (property.slug !== slug) permanentRedirect(`/property/${property.slug}`);
  const similar = await getSimilar(property.id).catch(() => []);
  const section = property.kind === "land" ? { name: "Land", href: "/land" } : { name: "Homes", href: "/homes" };
  return (
    <article className="mx-auto w-full max-w-7xl px-4 py-8 md:px-8 md:py-12">
      <Breadcrumbs steps={[section]} />
      <JsonLd data={describeForSearchEngines(property)} />
      {property.status !== "published" && (
        <p className="mb-6 bg-champagne-300 p-4 font-semibold">
          {property.status === "sold" ? "This property is sold." : "The seller has accepted an offer. The sale is not complete."}
        </p>
      )}
      <Gallery images={property.images} title={property.title} />
      <div className="mt-8 grid gap-10 lg:grid-cols-[minmax(0,1fr)_22rem]">
        <div className="min-w-0">
          <h1 className="break-words font-display text-4xl font-semibold text-balance text-green-900 md:text-5xl">{property.title}</h1>
          <p className="mt-2 text-lg text-ink-600">{property.location_label}</p>
          <p className="mt-4 text-3xl font-semibold text-green-900">
            {formatMoney(property.price, property.currency)}
            {property.is_negotiable && <span className="ml-3 text-base font-normal text-ink-600">Negotiable</span>}
          </p>
          <div className="mt-4">
            <BadgeRow badges={property.badges} />
          </div>
          <Section title="Facts">
            <Facts property={property} />
          </Section>
          <Section title="Description">
            <p className="max-w-prose whitespace-pre-line break-words leading-relaxed">{property.description}</p>
          </Section>
          {property.amenities.length > 0 && (
            <Section title="What it has">
              <ul className="grid list-disc gap-2 pl-5 sm:grid-cols-2">
                {property.amenities.map((amenity) => (
                  <li key={amenity.code}>{amenity.name}</li>
                ))}
              </ul>
            </Section>
          )}
          <Section title="Checks">
            <Checks checks={property.checks} />
          </Section>
          {property.map && (
            <Section title="Where it is">
              <p className="leading-relaxed">
                {property.map.is_exact ? "The seller shows the exact position." : "The point is approximate. The property is within about 900 metres of it."}
              </p>
              <Button asChild variant="outline" className="mt-4">
                <a
                  href={`https://www.google.com/maps/search/?api=1&query=${property.map.latitude},${property.map.longitude}`}
                  target="_blank"
                  rel="noreferrer"
                >
                  Open in Google Maps
                </a>
              </Button>
            </Section>
          )}
        </div>
        <aside className="h-fit rounded border border-green-900/20 bg-white p-5" aria-label="Seller">
          <p className="break-words text-lg font-semibold">{property.seller.display_name}</p>
          <p className="text-ink-600">{SELLER_CATEGORIES[property.seller.category].label}</p>
          <p className="mt-2 text-sm">
            {property.seller.seller_verified ? "Seller Verified: KWELI identified this seller." : "KWELI has not verified this seller yet."}
          </p>
          <p className="mt-4 border-t border-green-900/20 pt-4 text-sm leading-relaxed">
            Enquiries are not open yet. Never pay for a property before you have seen it and your own advocate has checked it.
          </p>
          <p className="mt-4 text-sm text-ink-600">Reference {property.reference}</p>
        </aside>
      </div>
      {similar.length > 0 && (
        <Section title="Similar properties">
          <ul className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
            {similar.map((other) => (
              <li key={other.id}>
                <PropertyCard property={other} />
              </li>
            ))}
          </ul>
        </Section>
      )}
    </article>
  );
}

function describeForSearchEngines(property: PropertyDetail) {
  const url = new URL(`/property/${property.slug}`, siteUrl()).href;
  const availability = { published: "InStock", under_offer: "LimitedAvailability", sold: "SoldOut" }[property.status as string];
  return {
    "@type": "RealEstateListing",
    name: property.title,
    description: property.description,
    url,
    datePosted: property.published_at.slice(0, 10),
    image: property.images.slice(0, 5).map((image) => image.url_1600),
    offers: {
      "@type": "Offer",
      price: property.price,
      priceCurrency: property.currency,
      availability: availability && `https://schema.org/${availability}`,
      url,
    },
  };
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="mt-10">
      <h2 className="mb-4 font-display text-3xl font-semibold text-green-900">{title}</h2>
      {children}
    </section>
  );
}

function Facts({ property }: { property: PropertyDetail }) {
  return (
    <FactList
      facts={[
        ["Type", property.category_name],
        ["Size of the land", property.land_size_sqm && property.land_size_unit && formatArea(property.land_size_sqm, property.land_size_unit)],
        ["Bedrooms", property.bedrooms],
        ["Bathrooms", property.bathrooms],
        ["Floor area", property.floor_area_sqm && formatArea(property.floor_area_sqm, "sqm")],
        ["Year built", property.year_built],
        ["Condition", property.condition && CONDITIONS[property.condition]],
        ["Land held as", TENURES[property.tenure]],
        ["Years left on the lease", property.lease_years_remaining],
        ["Certificate of title", property.has_title ? "Yes, says the seller" : "No, says the seller"],
        ["Mortgage, caveat or dispute", property.encumbrances_declared ? "Declared by the seller" : "None declared"],
        ["People living on or using it", property.occupants_declared ? "Declared by the seller" : "None declared"],
        ...property.features.map((feature): [string, string] => [feature.label, feature.value]),
      ]}
    />
  );
}

const CHECK_NAMES: Record<PropertyDetail["checks"][number]["type"], string> = {
  document_review: "Documents Reviewed",
  inspection: "Independently Inspected",
  kweli_verified: "KWELI Verified",
};

function Checks({ checks }: { checks: PropertyDetail["checks"] }) {
  if (checks.length === 0) {
    return (
      <p className="leading-relaxed">
        No checks are current for this property.{" "}
        <Link href="/verification" className={textLink}>
          What KWELI checks
        </Link>
      </p>
    );
  }
  return (
    <>
      <ol className="grid gap-5 border-l-2 border-gold-500 pl-5">
        {checks.map((check) => (
          <li key={check.type}>
            <h3 className="font-semibold">{CHECK_NAMES[check.type]}</h3>
            <p className="text-sm text-ink-600">
              {formatDate(check.performed_on)}, by: {check.performed_by_kind}. Valid until {formatDate(check.valid_until)}.
            </p>
            {check.summary && <p className="mt-1 leading-relaxed">{check.summary}</p>}
            {check.limitations && <p className="mt-1 text-sm leading-relaxed">Limits: {check.limitations}</p>}
          </li>
        ))}
      </ol>
      <p className="mt-5 max-w-prose text-sm leading-relaxed">{LIMITATION_TEXT}</p>
    </>
  );
}

function NotAvailable() {
  return (
    <PageIntro title="This property is not available at the moment.">
      <p>It may be paused, in review or no longer for sale.</p>
      <Button asChild className="mt-6">
        <Link href="/properties">Search other properties</Link>
      </Button>
    </PageIntro>
  );
}
