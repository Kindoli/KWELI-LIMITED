import { headers } from "next/headers";
import { notFound, redirect } from "next/navigation";
import type { PropertyCardData } from "@/features/properties/types";
import type {
  District,
  Listing,
  ListingItem,
  ListingStatus,
  LocationPage,
  Place,
  PropertyDetail,
  Reference,
  SearchPage,
  Sitemap,
} from "./api-client";
import type { components } from "./api-types";

type Me = components["schemas"]["Me"];

/** Reads from the API while a page is prepared on the server, passing on the visitor's cookie. */
async function read(path: string): Promise<Response> {
  const visitor = await headers();
  const cookie = visitor.get("cookie") ?? "";
  // The visitor's address, so that the API limits each visitor and not this website. See proxy.ts.
  const address = visitor.get("x-forwarded-for")?.split(",").at(-1)?.trim() ?? "";
  return fetch(`${process.env.API_INTERNAL_URL}/api/v1${path}`, {
    headers: { cookie, "X-KWELI-Client-IP": address },
    cache: "no-store",
    signal: AbortSignal.timeout(10_000),
  });
}

/** The logged-in person, "code needed" when only the password was given, or null. */
export async function findMe(): Promise<Me | "code needed" | null> {
  const response = await read("/auth/me");
  if (response.ok) return response.json();
  if (response.status === 401) return null;
  if (response.status === 403) return "code needed";
  throw new Error(`The API answered ${response.status} for the current user`);
}

/** For private pages: sends visitors to log in first, then back to `path`. The API checks again on every request. */
export async function requireMe(path: string): Promise<Me> {
  const me = await findMe();
  const next = `next=${encodeURIComponent(path)}`;
  if (me === null) redirect(`/login?${next}`);
  if (me === "code needed") redirect(`/mfa?${next}`);
  return me;
}

/** Reads one thing. Missing things show the "page not found" page. */
async function get<T>(path: string): Promise<T> {
  const response = await read(path);
  if (response.status === 404 || response.status === 422) notFound();
  if (!response.ok) throw new Error(`The API answered ${response.status} for ${path}`);
  return response.json();
}

export const getReference = () => get<Reference>("/reference");
export const getDistricts = () => get<District[]>("/districts");
export const getPlaces = () => get<Place[]>("/locations");

/** For seller pages. Someone without a seller profile is sent to create one. */
export async function requireSeller(path: string): Promise<Me> {
  const me = await requireMe(path);
  if (me.sellers.length === 0) redirect("/seller");
  return me;
}

export const getMyListing = (id: string) => get<Listing>(`/properties/${encodeURIComponent(id)}/private`);

export function getMyListings(status: ListingStatus | undefined, page: number) {
  const query = new URLSearchParams({ page: String(page), ...(status && { status }) });
  return get<{ items: ListingItem[]; page: number; page_size: number; total: number }>(`/properties/mine?${query}`);
}

/** The public page of a listing, or null when it was public once and is not now. */
export async function getProperty(slug: string): Promise<PropertyDetail | null> {
  const response = await read(`/properties/${encodeURIComponent(slug)}`);
  if (response.status === 410) return null;
  if (response.status === 404 || response.status === 422) notFound();
  if (!response.ok) throw new Error(`The API answered ${response.status} for a property`);
  return response.json();
}

export const searchProperties = (query: URLSearchParams) => get<SearchPage>(`/properties?${query}`);
export const getFeatured = () => get<PropertyCardData[]>("/properties/featured?limit=6");
export const getLatest = () => get<PropertyCardData[]>("/properties/latest?limit=6");
export const getSimilar = (id: string) => get<PropertyCardData[]>(`/properties/${id}/similar`);
export const getLocation = (slug: string) => get<LocationPage>(`/locations/${encodeURIComponent(slug)}`);
export const getSitemap = () => get<Sitemap>("/sitemap");
