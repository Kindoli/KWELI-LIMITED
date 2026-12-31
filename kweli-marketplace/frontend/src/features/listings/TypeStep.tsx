"use client";

import { useState } from "react";
import { FormMessage } from "@/components/ui/form-message";
import type { Listing, Reference } from "@/lib/api-client";
import { CategoryField } from "./CategoryField";
import { SaveButtons } from "./SaveButtons";
import { useListingForm } from "./use-listing-form";

export function TypeStep({ listing, categories }: { listing: Listing; categories: Reference["categories"] }) {
  const [category, setCategory] = useState(listing.category_code);
  const form = useListingForm(listing, "type", () => ({ category_code: category }));
  const kind = categories.find((option) => option.code === category)?.kind;
  return (
    <form {...form.formProps} className="grid gap-5">
      <FormMessage problem={form.problem} success={form.success} />
      <CategoryField categories={categories} value={category} onChange={setCategory} error={form.problem?.fields.category_code} />
      {listing.kind === "home" && kind === "land" && <p>Rooms, floor area, year and condition will be removed, because land has none.</p>}
      <SaveButtons listing={listing} form={form} />
    </form>
  );
}
