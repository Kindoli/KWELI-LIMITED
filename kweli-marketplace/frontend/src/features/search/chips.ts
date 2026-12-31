import { TENURES } from "@/features/properties/labels";
import { statuses } from "@/features/verification/statuses";
import type { District, Place, Reference } from "@/lib/api-client";
import { formatMoney } from "@/lib/format";
import type { Filters } from "./filters";

export type Choices = { reference: Reference; places: Place[]; districts: District[] };
export type Chip = { label: string; without: Filters };

/** One entry for each active filter, with the search that remains when it is removed. */
export function listChips(filters: Filters, { reference, places, districts }: Choices): Chip[] {
  const name = (options: { name: string; code?: string; slug?: string }[], code: string) =>
    options.find((option) => (option.code ?? option.slug) === code)?.name ?? code;
  const rest = { ...filters, page: 1 };
  const drop = (change: Partial<Filters>): Filters => ({ ...rest, ...change });
  const each = <Key extends "category" | "district" | "location" | "tenure" | "status" | "amenities">(
    key: Key,
    label: (code: Filters[Key][number]) => string,
  ): Chip[] =>
    filters[key].map((code) => ({ label: label(code), without: drop({ [key]: filters[key].filter((other) => other !== code) }) }));
  const maybe = (value: string | boolean | undefined, label: string, change: Partial<Filters>): Chip[] =>
    value ? [{ label, without: drop(change) }] : [];

  const money = (amount = "") => formatMoney(amount, filters.currency);
  const sort = filters.sort === "relevance" ? undefined : filters.sort;
  return [
    ...maybe(filters.q, `“${filters.q}”`, { q: undefined, sort }),
    ...maybe(filters.kind, filters.kind === "land" ? "Land" : "Homes", { kind: undefined }),
    ...each("category", (code) => name(reference.categories, code)),
    ...each("district", (slug) => `${name(districts, slug)} District`),
    ...each("location", (slug) => name(places, slug)),
    ...maybe(filters.price_min, `From ${money(filters.price_min)}`, { price_min: undefined }),
    ...maybe(filters.price_max, `Up to ${money(filters.price_max)}`, { price_max: undefined }),
    ...maybe(filters.land_min, `Land from ${filters.land_min} ${filters.land_unit}`, { land_min: undefined }),
    ...maybe(filters.land_max, `Land up to ${filters.land_max} ${filters.land_unit}`, { land_max: undefined }),
    ...maybe(filters.bedrooms_min, `${filters.bedrooms_min}+ bedrooms`, { bedrooms_min: undefined }),
    ...maybe(filters.bathrooms_min, `${filters.bathrooms_min}+ bathrooms`, { bathrooms_min: undefined }),
    ...each("tenure", (code) => TENURES[code]),
    ...each("status", (code) => statuses.find((status) => status.code === code)?.name ?? code),
    ...each("amenities", (code) => name(reference.amenities, code)),
    ...maybe(filters.is_luxury, "Luxury", { is_luxury: undefined }),
  ];
}
