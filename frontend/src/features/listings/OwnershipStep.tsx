"use client";

import { useState } from "react";
import { ChoiceField, Field, SelectField, TextAreaField } from "@/components/ui/field";
import { FormMessage } from "@/components/ui/form-message";
import { TENURES, toChoices } from "@/features/properties/labels";
import type { Listing } from "@/lib/api-client";
import { answerOf, numberOf, textOf, toAnswer } from "@/lib/form-values";
import { SaveButtons } from "./SaveButtons";
import { useListingForm } from "./use-listing-form";

const yesOrNo = [
  { value: "yes", label: "Yes" },
  { value: "no", label: "No" },
];

export function OwnershipStep({ listing }: { listing: Listing }) {
  const [tenure, setTenure] = useState<string>(listing.tenure ?? "");
  const [hasTitle, setHasTitle] = useState(toAnswer(listing.has_title));
  const [hasEncumbrances, setHasEncumbrances] = useState(toAnswer(listing.has_encumbrances));
  const [hasOccupants, setHasOccupants] = useState(toAnswer(listing.has_occupants));
  const form = useListingForm(listing, "ownership", (data) => ({
    tenure: textOf(data, "tenure"),
    lease_years_remaining: numberOf(data, "lease_years_remaining"),
    has_title: answerOf(data, "has_title"),
    title_reference: textOf(data, "title_reference"),
    no_title_reason: textOf(data, "no_title_reason"),
    has_encumbrances: answerOf(data, "has_encumbrances"),
    encumbrance_details: textOf(data, "encumbrance_details"),
    has_occupants: answerOf(data, "has_occupants"),
    occupant_details: textOf(data, "occupant_details"),
  }));
  const fields = form.problem?.fields ?? {};
  return (
    <form {...form.formProps} className="grid gap-5">
      <FormMessage problem={form.problem} success={form.success} />
      <SelectField label="How is the land held?" name="tenure" value={tenure} onChange={(event) => setTenure(event.target.value)} error={fields.tenure}>
        <option value="">Choose one</option>
        {toChoices(TENURES).map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </SelectField>
      {tenure === "leasehold" && (
        <Field
          label="Years left on the lease"
          name="lease_years_remaining"
          inputMode="numeric"
          defaultValue={listing.lease_years_remaining ?? ""}
          error={fields.lease_years_remaining}
        />
      )}

      <ChoiceField legend="Is there a certificate of title?" name="has_title" choices={yesOrNo} value={hasTitle} onChange={setHasTitle} error={fields.has_title} />
      {hasTitle === "yes" && (
        <Field
          label="Title reference"
          hint="Block and plot, or volume and folio. Only KWELI sees it."
          name="title_reference"
          maxLength={120}
          defaultValue={listing.title_reference ?? ""}
          error={fields.title_reference}
        />
      )}
      {hasTitle === "no" && (
        <TextAreaField
          label="Why is there no certificate?"
          hint="Only KWELI sees this. Buyers see that there is no certificate."
          name="no_title_reason"
          maxLength={1000}
          defaultValue={listing.no_title_reason ?? ""}
          error={fields.no_title_reason}
        />
      )}

      <ChoiceField
        legend="Is there a mortgage, caveat or dispute?"
        name="has_encumbrances"
        choices={yesOrNo}
        value={hasEncumbrances}
        onChange={setHasEncumbrances}
        error={fields.has_encumbrances}
      />
      {hasEncumbrances === "yes" && (
        <TextAreaField
          label="Describe it"
          hint="Only KWELI sees the details. Buyers see that you declared something."
          name="encumbrance_details"
          maxLength={1000}
          defaultValue={listing.encumbrance_details ?? ""}
          error={fields.encumbrance_details}
        />
      )}

      <ChoiceField
        legend="Does anyone live on or use the property?"
        name="has_occupants"
        choices={yesOrNo}
        value={hasOccupants}
        onChange={setHasOccupants}
        error={fields.has_occupants}
      />
      {hasOccupants === "yes" && (
        <TextAreaField
          label="Who are they?"
          hint="Such as tenants, family or neighbours who farm it. Only KWELI sees the details."
          name="occupant_details"
          maxLength={1000}
          defaultValue={listing.occupant_details ?? ""}
          error={fields.occupant_details}
        />
      )}
      <SaveButtons listing={listing} form={form} />
    </form>
  );
}
