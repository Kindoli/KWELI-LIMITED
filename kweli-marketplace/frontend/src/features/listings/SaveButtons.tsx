import { Button } from "@/components/ui/button";
import type { Listing } from "@/lib/api-client";
import { isUnfinished } from "./steps";
import type { ListingFormState } from "./use-listing-form";

type Props = { listing: Listing; form: Pick<ListingFormState, "busy" | "needsConfirmation"> };

export function SaveButtons({ listing, form }: Props) {
  const label = isUnfinished(listing.status) ? "Save and continue" : "Save";
  return (
    <div className="flex flex-wrap gap-3">
      {/* Enter presses the first button of a form, so the one with consequences comes second */}
      <Button variant={form.needsConfirmation ? "outline" : "primary"} disabled={form.busy}>
        {form.busy ? "Saving" : label}
      </Button>
      {form.needsConfirmation && (
        <Button name="confirm" value="yes" variant="secondary" disabled={form.busy}>
          Save and send for review
        </Button>
      )}
    </div>
  );
}
