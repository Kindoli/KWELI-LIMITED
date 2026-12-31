import type { SearchPage } from "@/lib/api-client";
import { toSqm, type AreaUnit } from "@/lib/format";
import type { StatusCode } from "@/features/verification/statuses";

/* The filters live in the page address, so a search can be shared, saved and reopened with the Back button. */

type Card = SearchPage["items"][number];

export const SORTS = {
  relevance: "Best match",
  newest: "Newest",
  price_asc: "Price, lowest first",
  price_desc: "Price, highest first",
  size_asc: "Land, smallest first",
  size_desc: "Land, largest first",
} as const;
export type Sort = keyof typeof SORTS;

export type Filters = {
  q?: string;
  kind?: Card["kind"];
  category: string[];
  district: string[];
  location: string[];
  price_min?: string;
  price_max?: string;
  currency: "UGX" | "USD";
  land_min?: string;
  land_max?: string;
  land_unit: AreaUnit;
  bedrooms_min?: string;
  bathrooms_min?: string;
  tenure: Card["tenure"][];
  status: StatusCode[];
  amenities: string[];
  is_luxury?: boolean;
  sort?: Sort;
  page: number;
};

export type RawParams = Record<string, string | string[] | undefined>;

const TENURES: Card["tenure"][] = ["mailo", "freehold", "leasehold", "customary"];
const CHECKS: StatusCode[] = ["seller_verified", "documents_reviewed", "independently_inspected", "kweli_verified"];

/** Reads an address. Anything that makes no sense is left out, so an old or mistyped link still works. */
export function parseFilters(raw: RawParams): Filters {
  const all = (name: string) => [raw[name] ?? []].flat().map((value) => value.trim());
  const one = (name: string) => all(name)[0] || undefined;
  const codes = (name: string) => [...new Set(all(name))].filter((value) => /^[a-z0-9_-]{1,60}$/.test(value)).slice(0, 30);
  const known = <T extends string>(name: string, options: readonly T[]) => options.filter((option) => all(name).includes(option));
  const number = (name: string, pattern = /^\d{1,12}(\.\d{1,2})?$/) => {
    const value = one(name)?.replace(/[,\s]/g, "");
    return value && pattern.test(value) ? value : undefined;
  };
  const rooms = (name: string) => {
    const value = number(name, /^\d{1,2}$/);
    return value && Number(value) >= 1 && Number(value) <= 50 ? String(Number(value)) : undefined;
  };
  // Someone who swaps the two boxes means the same range
  const range = (low: string, high: string) => {
    const [from, to] = [number(low), number(high)];
    return from && to && Number(from) > Number(to) ? [to, from] : [from, to];
  };
  const typed = one("q")?.slice(0, 100) ?? "";
  const q = typed.length >= 2 ? typed : undefined;
  const [price_min, price_max] = range("price_min", "price_max");
  const [land_min, land_max] = range("land_min", "land_max");
  const sort = known("sort", Object.keys(SORTS) as Sort[])[0];
  // The form has one box for both: "district/wakiso" or "kira-town"
  const places = all("place").filter(Boolean);
  const chosen = {
    district: places.filter((place) => place.startsWith("district/")).map((place) => place.slice(9)),
    location: places.filter((place) => !place.startsWith("district/")),
  };
  raw = { ...raw, district: [...all("district"), ...chosen.district], location: [...all("location"), ...chosen.location] };
  return {
    q,
    kind: known("kind", ["land", "home"] as const)[0],
    category: codes("category"),
    district: codes("district"),
    location: codes("location"),
    price_min,
    price_max,
    currency: one("currency") === "USD" ? "USD" : "UGX",
    land_min,
    land_max,
    land_unit: known("land_unit", ["decimal", "acre", "sqm", "hectare"] as const)[0] ?? "decimal",
    bedrooms_min: rooms("bedrooms_min"),
    bathrooms_min: rooms("bathrooms_min"),
    tenure: known("tenure", TENURES),
    status: known("status", CHECKS),
    amenities: codes("amenities"),
    is_luxury: one("is_luxury") === "true" || undefined,
    sort: sort === "relevance" && !q ? undefined : sort,
    page: Math.min(Math.max(Math.trunc(Number(one("page"))) || 1, 1), 50),
  };
}

function toParams(filters: Partial<Filters>): URLSearchParams {
  const query = new URLSearchParams();
  for (const [name, value] of Object.entries(filters)) {
    for (const item of [value ?? []].flat()) query.append(name, String(item));
  }
  return query;
}

/** The address of a search, without anything that a filter would have anyway. */
export function toAddress(base: string, filters: Filters): string {
  const query = toParams({
    ...filters,
    currency: filters.currency === "USD" ? "USD" : undefined,
    land_unit: filters.land_min || filters.land_max ? filters.land_unit : undefined,
    page: filters.page > 1 ? filters.page : undefined,
  }).toString();
  return query ? `${base}?${query}` : base;
}

/** The same filters for the API, which measures land only in square metres. */
export function toApiQuery({ land_min, land_max, land_unit, ...rest }: Filters): URLSearchParams {
  const query = toParams(rest);
  if (land_min) query.set("land_min_sqm", toSqm(Number(land_min), land_unit));
  if (land_max) query.set("land_max_sqm", toSqm(Number(land_max), land_unit));
  return query;
}

/** Is anything chosen? The order and the page are not filters. */
export const hasFilters = (filters: Filters) => toAddress("", { ...filters, sort: undefined, page: 1, currency: "UGX" }) !== "";
