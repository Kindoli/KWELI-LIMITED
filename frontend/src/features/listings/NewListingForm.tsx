"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { SelectField } from "@/components/ui/field";
import { FormMessage } from "@/components/ui/form-message";
import { ApiError, send, type Listing, type Reference } from "@/lib/api-client";
import { goTo } from "@/lib/navigation";
import { useForm } from "@/lib/use-form";
import { CategoryField } from "./CategoryField";
import { stepLink } from "./steps";

type Props = { sellers: { id: string; display_name: string }[]; categories: Reference["categories"] };

export function NewListingForm({ sellers, categories }: Props) {
  const [category, setCategory] = useState("");
  const { formProps, busy, problem, success } = useForm(async (data) => {
    if (!category) throw new ApiError(0, "missing", "", { category_code: "Choose a type." });
    const listing = await send<Listing>("POST", "/properties", {
      seller_id: data.get("seller_id") ?? sellers[0]?.id,
      category_code: category,
    });
    goTo(stepLink(listing, "facts"));
  });
  return (
    <form {...formProps} className="grid gap-5">
      <FormMessage problem={problem} success={success} />
      {sellers.length > 1 && (
        <SelectField label="Sell as" name="seller_id">
          {sellers.map((seller) => (
            <option key={seller.id} value={seller.id}>
              {seller.display_name}
            </option>
          ))}
        </SelectField>
      )}
      <CategoryField categories={categories} value={category} onChange={setCategory} error={problem?.fields.category_code} />
      <Button disabled={busy}>{busy ? "Creating draft" : "Continue"}</Button>
    </form>
  );
}
