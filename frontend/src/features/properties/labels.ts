import type { Listing, ListingStatus, PrivateDocument, SellerProfile } from "@/lib/api-client";
import type { AreaUnit } from "@/lib/format";

/* Words for the codes in the database. TypeScript complains here if the API adds a code without a word. */

export const TENURES: Record<NonNullable<Listing["tenure"]>, string> = {
  mailo: "Mailo",
  freehold: "Freehold",
  leasehold: "Leasehold",
  customary: "Customary",
};

export const UNITS: Record<AreaUnit, string> = {
  decimal: "Decimals",
  acre: "Acres",
  sqm: "Square metres",
  hectare: "Hectares",
};

export const CONDITIONS: Record<NonNullable<Listing["condition"]>, string> = {
  new: "New",
  excellent: "Excellent",
  good: "Good",
  needs_work: "Needs work",
  under_construction: "Under construction",
};

export const STATUSES: Record<ListingStatus, string> = {
  draft: "Draft",
  submitted: "In review",
  changes_requested: "Changes needed",
  published: "Published",
  paused: "Paused",
  under_offer: "Under offer",
  sold: "Sold",
  withdrawn: "Withdrawn",
  expired: "Expired",
  rejected: "Not accepted",
};

export const DOCUMENT_TYPES: Record<PrivateDocument["document_type"], string> = {
  certificate_of_title: "Certificate of title",
  registry_search: "Registry search",
  survey_plan: "Survey plan",
  sale_agreement: "Earlier sale agreement",
  lease: "Lease",
  building_permit: "Building permit",
  valuation: "Valuation",
  family_consent: "Family consent",
  authority_to_sell: "Authority to sell",
  other: "Other",
};

export const SELLER_CATEGORIES: Record<SellerProfile["category"], { label: string; hint: string }> = {
  individual_owner: { label: "Owner of a home", hint: "You sell your own house or apartment." },
  landowner: { label: "Landowner", hint: "You sell your own land." },
  agent: { label: "Agent", hint: "You sell for owners, in your own name." },
  agency: { label: "Agency", hint: "A business that sells for owners." },
  developer: { label: "Developer", hint: "A business that builds or divides estates." },
};

/** "Record" entries as value and label, for select boxes and radio buttons. */
export function toChoices<Code extends string>(words: Record<Code, string>) {
  return (Object.entries(words) as [Code, string][]).map(([value, label]) => ({ value, label }));
}
