import type { Listing } from "@/lib/api-client";

/** The steps of the listing form, and the missing items that belong to each. */
export const steps = [
  { id: "type", label: "Type", items: [] },
  { id: "facts", label: "Facts", items: ["title", "description", "land_size", "bedrooms", "bathrooms"] },
  { id: "location", label: "Location", items: ["location", "address", "position"] },
  { id: "price", label: "Price", items: ["price"] },
  { id: "photos", label: "Photographs", items: ["images"] },
  {
    id: "ownership",
    label: "Ownership and documents",
    items: [
      "tenure",
      "lease_years_remaining",
      "has_title",
      "title_reference",
      "no_title_reason",
      "has_encumbrances",
      "encumbrance_details",
      "has_occupants",
      "occupant_details",
    ],
  },
  { id: "review", label: "Review", items: [] },
] as const satisfies readonly { id: string; label: string; items: readonly string[] }[];

export type StepId = (typeof steps)[number]["id"];

export const isStep = (value: unknown): value is StepId => steps.some((step) => step.id === value);

export function stepOf(item: string): StepId {
  return steps.find((step) => (step.items as readonly string[]).includes(item))?.id ?? "review";
}

export function nextStep(id: StepId): StepId {
  const index = steps.findIndex((step) => step.id === id);
  return steps[index + 1]?.id ?? "review";
}

export const stepLink = (listing: Pick<Listing, "id">, step: StepId) => `/seller/listings/${listing.id}?step=${step}`;

const locked: Listing["status"][] = ["submitted", "sold", "withdrawn", "rejected"];
export const isEditable = (status: Listing["status"]) => !locked.includes(status);

/** Before approval, the last step sends the listing in. Afterwards, each change is live when it is saved. */
export const isUnfinished = (status: Listing["status"]) => status === "draft" || status === "changes_requested";
