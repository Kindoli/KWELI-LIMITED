"use client";

import { CheckboxField, Field, SelectField } from "@/components/ui/field";
import { FormMessage } from "@/components/ui/form-message";
import type { Listing } from "@/lib/api-client";
import { numberOf } from "@/lib/form-values";
import { formatMoney } from "@/lib/format";
import { SaveButtons } from "./SaveButtons";
import { useListingForm } from "./use-listing-form";

export function PriceStep({ listing }: { listing: Listing }) {
  const form = useListingForm(listing, "price", (data) => ({
    price: numberOf(data, "price"),
    currency: data.get("currency"),
    is_negotiable: data.get("is_negotiable") === "on",
  }));
  const fields = form.problem?.fields;
  return (
    <form {...form.formProps} className="grid gap-5">
      <FormMessage problem={form.problem} success={form.success} />
      <div className="grid gap-5 sm:grid-cols-[10rem_1fr]">
        <SelectField label="Currency" name="currency" defaultValue={listing.currency} error={fields?.currency}>
          <option value="UGX">UGX</option>
          <option value="USD">USD</option>
        </SelectField>
        <Field
          label="Price"
          name="price"
          inputMode="decimal"
          defaultValue={listing.price ? formatMoney(listing.price, "").trim() : ""}
          error={fields?.price}
        />
      </div>
      <CheckboxField label="The price is negotiable" name="is_negotiable" defaultChecked={listing.is_negotiable} />
      <SaveButtons listing={listing} form={form} />
    </form>
  );
}
