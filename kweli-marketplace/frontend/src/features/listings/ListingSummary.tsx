import { CONDITIONS, TENURES, UNITS } from "@/features/properties/labels";
import { FactList } from "@/features/properties/FactList";
import type { Listing } from "@/lib/api-client";
import { formatMoney } from "@/lib/format";

const yesNo = (value: boolean | null) => (value === null ? null : value ? "Yes" : "No");

/** Everything the seller wrote, for a last look. */
export function ListingSummary({ listing }: { listing: Listing }) {
  const { location } = listing;
  return (
    <section aria-labelledby="summary-title">
      <h2 id="summary-title" className="mb-4 text-lg font-semibold">
        Your answers
      </h2>
      <FactList
        facts={[
          ["Title", listing.title],
          ["Price", listing.price && `${formatMoney(listing.price, listing.currency)}${listing.is_negotiable ? ", negotiable" : ""}`],
          ["Size", listing.land_size && `${Number(listing.land_size).toLocaleString("en-GB")} ${UNITS[listing.land_size_unit ?? "sqm"].toLowerCase()}`],
          ["Bedrooms", listing.bedrooms],
          ["Bathrooms", listing.bathrooms],
          ["Floor area", listing.floor_area_sqm && `${Number(listing.floor_area_sqm).toLocaleString("en-GB")} m²`],
          ["Year built", listing.year_built],
          ["Condition", listing.condition && CONDITIONS[listing.condition]],
          ["Land held as", listing.tenure && TENURES[listing.tenure]],
          ["Years left on the lease", listing.lease_years_remaining],
          ["Certificate of title", yesNo(listing.has_title)],
          ["Title reference (private)", listing.title_reference],
          ["Why no certificate (private)", listing.no_title_reason],
          ["Mortgage, caveat or dispute", yesNo(listing.has_encumbrances)],
          ["Details (private)", listing.encumbrance_details],
          ["People living on or using it", yesNo(listing.has_occupants)],
          ["Who they are (private)", listing.occupant_details],
          ["Address (private)", location?.address],
          ["Map position", location?.latitude && `${location.latitude}, ${location.longitude}`],
          ["Buyers see the position", location?.latitude && (location.show_exact ? "Exactly" : "Within 900 m")],
          ["Photographs", listing.images.length],
          ["Private documents", listing.documents.length],
        ]}
      />
      {listing.description && <p className="mt-6 whitespace-pre-line break-words leading-relaxed">{listing.description}</p>}
    </section>
  );
}
