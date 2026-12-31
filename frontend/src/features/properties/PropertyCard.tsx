import { House, LandPlot } from "lucide-react";
import Link from "next/link";
import { BadgeRow } from "@/features/verification/BadgeRow";
import { formatArea, formatMoney } from "@/lib/format";
import { TENURES } from "./labels";
import type { PropertyCardData } from "./types";

export function plural(count: number | null, word: string) {
  return count === null ? null : `${count} ${word}${count === 1 ? "" : "s"}`;
}

/** One listing in a grid. The title of a real listing links to its own page. */
export function PropertyCard({ property, isSample = false }: { property: PropertyCardData; isSample?: boolean }) {
  const Icon = property.kind === "land" ? LandPlot : House;
  const facts = [
    plural(property.bedrooms, "bedroom"),
    plural(property.bathrooms, "bathroom"),
    property.land_size_sqm && property.land_size_unit
      ? formatArea(property.land_size_sqm, property.land_size_unit)
      : null,
    TENURES[property.tenure],
  ].filter(Boolean);

  return (
    <article className="relative flex h-full flex-col overflow-hidden rounded border border-green-900/15 bg-white">
      <div className="relative flex aspect-[3/2] items-center justify-center bg-green-900">
        {property.cover_image_url ? (
          // eslint-disable-next-line @next/next/no-img-element -- the API already made small sizes
          <img src={property.cover_image_url} alt="" loading="lazy" className="absolute inset-0 size-full object-cover" />
        ) : (
          <Icon aria-hidden strokeWidth={1} className="size-20 text-gold-500" />
        )}
        <div className="absolute left-3 top-3 flex gap-2 text-xs font-medium">
          {isSample && <span className="bg-champagne-300 px-2 py-1 text-green-950">Sample</span>}
          {property.is_featured && <span className="bg-white px-2 py-1 text-ink-600">Featured</span>}
        </div>
      </div>
      <div className="flex grow flex-col gap-2 p-5">
        <p className="text-xl font-semibold text-green-900">{formatMoney(property.price, property.currency)}</p>
        <h3 className="font-medium">
          {isSample ? (
            property.title
          ) : (
            <Link href={`/property/${property.slug}`} className="after:absolute after:inset-0">
              {property.title}
            </Link>
          )}
        </h3>
        <p className="text-sm text-ink-600">{property.location_label}</p>
        <p className="mb-2 text-sm text-ink-600">{facts.join(" · ")}</p>
        <div className="mt-auto">
          <BadgeRow badges={property.badges} />
        </div>
      </div>
    </article>
  );
}
