import type { PropertyCardData } from "./types";

/* Invented listings, for tests only. */
const noChecks = {
  seller_verified: true,
  documents_reviewed: false,
  independently_inspected: false,
  kweli_verified: false,
};
const reviewed = { ...noChecks, documents_reviewed: true };
const inspected = { ...reviewed, independently_inspected: true };
const base = {
  currency: "UGX",
  cover_image_url: null,
  is_featured: false,
  status: "published",
  reference: "KW-P-000001",
  published_at: "2026-12-31T08:00:00Z",
} as const;
const land = { ...base, kind: "land", category: "residential_land", bedrooms: null, bathrooms: null } as const;
const home = { ...base, kind: "home", category: "house" } as const;

export const featuredSamples: PropertyCardData[] = [
  { ...home, id: "s1", slug: "sample-1", title: "Lakeside villa with garden", price: "1900000000", location_label: "Entebbe Town, Wakiso", land_size_sqm: "2023.43", land_size_unit: "decimal", bedrooms: 5, bathrooms: 4, tenure: "freehold", badges: { ...inspected, kweli_verified: true }, is_featured: true },
  { ...land, id: "s2", slug: "sample-2", title: "Level residential plot", price: "180000000", location_label: "Kira Town, Wakiso", land_size_sqm: "1011.71", land_size_unit: "decimal", tenure: "mailo", badges: reviewed, is_featured: true },
  { ...home, id: "s3", slug: "sample-3", title: "Three-bedroom apartment", price: "620000000", location_label: "Naguru, Kampala", land_size_sqm: null, land_size_unit: null, bedrooms: 3, bathrooms: 2, tenure: "leasehold", badges: inspected, is_featured: true },
];

export const latestSamples: PropertyCardData[] = [
  { ...land, id: "s4", slug: "sample-4", title: "One acre near the main road", price: "240000000", location_label: "Seeta, Mukono", land_size_sqm: "4046.86", land_size_unit: "acre", tenure: "freehold", badges: reviewed },
  { ...home, id: "s5", slug: "sample-5", title: "Family house with parking", price: "480000000", location_label: "Najjera, Wakiso", land_size_sqm: "505.86", land_size_unit: "decimal", bedrooms: 4, bathrooms: 3, tenure: "mailo", badges: reviewed },
  { ...land, id: "s6", slug: "sample-6", title: "Plot in a planned estate", price: "95000000", location_label: "Gayaza, Wakiso", land_size_sqm: "505.86", land_size_unit: "decimal", tenure: "mailo", badges: inspected },
];
