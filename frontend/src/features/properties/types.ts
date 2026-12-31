import type { AreaUnit } from "@/lib/format";
import type { Badges } from "@/features/verification/statuses";

/** The PropertyCard object from the API specification. Phase 5 replaces this with the generated type. */
export type PropertyCardData = {
  id: string;
  slug: string;
  title: string;
  kind: "land" | "home";
  price: string;
  currency: string;
  location_label: string;
  land_size_sqm: string | null;
  land_size_unit: AreaUnit | null;
  bedrooms: number | null;
  bathrooms: number | null;
  tenure: "mailo" | "freehold" | "leasehold" | "customary";
  cover_image_url: string | null;
  badges: Badges;
  is_featured: boolean;
};
