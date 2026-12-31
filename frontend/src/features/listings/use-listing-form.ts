"use client";

import { useRouter } from "next/navigation";
import { ApiError, send, type Listing } from "@/lib/api-client";
import { useForm } from "@/lib/use-form";
import { isUnfinished, nextStep, stepLink, stepOf, type StepId } from "./steps";

/** A gap in another step has no box on this page, so its sentence goes to the top of the form. */
function explainOtherSteps(error: unknown, step: StepId): unknown {
  if (!(error instanceof ApiError) || error.code !== "listing_incomplete") return error;
  const elsewhere = Object.entries(error.fields).filter(([item]) => stepOf(item) !== step);
  if (elsewhere.length === 0) return error;
  return new ApiError(error.status, error.code, `Complete the other steps first. ${elsewhere.map(([, message]) => message).join(" ")}`);
}

/**
 * Saves one step. A new listing then moves to the next step, and an approved one stays where it is.
 * If the API says that the change needs a new review, the person confirms with the second button.
 */
export function useListingForm(listing: Listing, step: StepId, read: (data: FormData) => object) {
  const router = useRouter();
  const form = useForm(async (data) => {
    const change = { ...read(data), confirm_material_change: data.get("confirm") === "yes" };
    const saved = await send<Listing>("PATCH", `/properties/${listing.id}`, change).catch((error) => {
      throw explainOtherSteps(error, step);
    });
    if (isUnfinished(saved.status)) router.push(stepLink(listing, nextStep(step)));
    else router.refresh();
    return "Saved.";
  });
  return { ...form, needsConfirmation: form.problem?.code === "material_change_confirmation_required" };
}

export type ListingFormState = ReturnType<typeof useListingForm>;
