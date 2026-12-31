"use client";

import { CheckboxField, Field, SelectField, TextAreaField } from "@/components/ui/field";
import { FormMessage } from "@/components/ui/form-message";
import { CONDITIONS, toChoices, UNITS } from "@/features/properties/labels";
import { ApiError, type Listing, type Reference } from "@/lib/api-client";
import { featuresOf, numberOf, textOf } from "@/lib/form-values";
import { SaveButtons } from "./SaveButtons";
import { useListingForm } from "./use-listing-form";

type Props = { listing: Listing; amenities: Reference["amenities"] };

export function FactsStep({ listing, amenities }: Props) {
  const isHome = listing.kind === "home";
  const form = useListingForm(listing, "facts", (data) => {
    const features = featuresOf(textOf(data, "features"));
    if (features === "unclear") {
      throw new ApiError(0, "unclear", "", { features: "Write each one as a name, a colon and a value, on its own line." });
    }
    const size = numberOf(data, "land_size");
    return {
      title: textOf(data, "title"),
      description: textOf(data, "description"),
      land_size: size,
      land_size_unit: size && data.get("land_size_unit"),
      ...(isHome && {
        bedrooms: numberOf(data, "bedrooms"),
        bathrooms: numberOf(data, "bathrooms"),
        floor_area_sqm: numberOf(data, "floor_area_sqm"),
        year_built: numberOf(data, "year_built"),
        condition: textOf(data, "condition"),
      }),
      amenities: data.getAll("amenities"),
      features,
    };
  });
  const fields = form.problem?.fields ?? {};
  const featureProblem = Object.entries(fields).find(([name]) => name.startsWith("features"))?.[1];
  return (
    <form {...form.formProps} className="grid gap-5">
      <FormMessage problem={form.problem} success={form.success} />
      <Field
        label="Title"
        hint="Say what it is and where. For example: Half-acre plot near the lake, Entebbe."
        name="title"
        maxLength={120}
        defaultValue={listing.title ?? ""}
        error={fields.title}
      />
      <TextAreaField
        label="Description"
        hint="Access, surroundings, water, power and the reason for selling. Leave out phone numbers."
        name="description"
        rows={8}
        maxLength={6000}
        defaultValue={listing.description ?? ""}
        error={fields.description}
      />
      <div className="grid gap-5 sm:grid-cols-2">
        <Field
          label={isHome ? "Size of the land (optional)" : "Size of the land"}
          name="land_size"
          inputMode="decimal"
          defaultValue={listing.land_size ? String(Number(listing.land_size)) : ""}
          error={fields.land_size}
        />
        <SelectField label="Unit" name="land_size_unit" defaultValue={listing.land_size_unit ?? "decimal"} error={fields.land_size_unit}>
          {toChoices(UNITS).map((unit) => (
            <option key={unit.value} value={unit.value}>
              {unit.label}
            </option>
          ))}
        </SelectField>
        {isHome && (
          <>
            <Field label="Bedrooms" name="bedrooms" inputMode="numeric" defaultValue={listing.bedrooms ?? ""} error={fields.bedrooms} />
            <Field label="Bathrooms" name="bathrooms" inputMode="numeric" defaultValue={listing.bathrooms ?? ""} error={fields.bathrooms} />
            <Field
              label="Floor area in m² (optional)"
              name="floor_area_sqm"
              inputMode="decimal"
              defaultValue={listing.floor_area_sqm ? String(Number(listing.floor_area_sqm)) : ""}
              error={fields.floor_area_sqm}
            />
            <Field label="Year built (optional)" name="year_built" inputMode="numeric" defaultValue={listing.year_built ?? ""} error={fields.year_built} />
            <SelectField label="Condition (optional)" name="condition" defaultValue={listing.condition ?? ""} error={fields.condition}>
              <option value="">Not stated</option>
              {toChoices(CONDITIONS).map((condition) => (
                <option key={condition.value} value={condition.value}>
                  {condition.label}
                </option>
              ))}
            </SelectField>
          </>
        )}
      </div>
      <fieldset>
        <legend className="text-sm font-semibold">What does it have?</legend>
        <div className="mt-1.5 grid gap-x-5 sm:grid-cols-2">
          {amenities
            .filter((amenity) => amenity.applies_to === "both" || amenity.applies_to === listing.kind)
            .map((amenity) => (
              <CheckboxField
                key={amenity.code}
                label={amenity.name}
                name="amenities"
                value={amenity.code}
                defaultChecked={listing.amenities.includes(amenity.code)}
              />
            ))}
        </div>
      </fieldset>
      <TextAreaField
        label="Other facts (optional)"
        hint="One on each line, such as Road frontage: 30 m"
        name="features"
        defaultValue={listing.features.map((feature) => `${feature.label}: ${feature.value}`).join("\n")}
        error={featureProblem}
      />
      <SaveButtons listing={listing} form={form} />
    </form>
  );
}
