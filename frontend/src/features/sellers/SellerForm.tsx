"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { ChoiceField, Field, TextAreaField } from "@/components/ui/field";
import { FormMessage } from "@/components/ui/form-message";
import { SELLER_CATEGORIES } from "@/features/properties/labels";
import { ApiError, send, type SellerProfile, type User } from "@/lib/api-client";
import { textOf } from "@/lib/form-values";
import { goTo } from "@/lib/navigation";
import { useForm } from "@/lib/use-form";

const categories = Object.entries(SELLER_CATEGORIES).map(([value, words]) => ({ value, ...words }));

export function SellerForm({ user }: { user: User }) {
  const [category, setCategory] = useState("");
  const isBusiness = category === "agency" || category === "developer";
  const { formProps, busy, problem, success } = useForm(async (data) => {
    if (!category) throw new ApiError(0, "missing", "", { category: "Choose what describes you best." });
    await send<SellerProfile>("POST", "/sellers/register", {
      category,
      display_name: textOf(data, "display_name") ?? "",
      legal_name: textOf(data, "legal_name") ?? "",
      registration_number: isBusiness ? textOf(data, "registration_number") : null,
      contact_email: textOf(data, "contact_email") ?? "",
      contact_phone: textOf(data, "contact_phone") ?? "",
      bio: textOf(data, "bio"),
    });
    goTo("/seller/listings/new");
  });
  const fields = problem?.fields;
  return (
    <form {...formProps} className="grid gap-5">
      <FormMessage problem={problem} success={success} />
      <ChoiceField legend="Who is selling?" name="category" choices={categories} value={category} onChange={setCategory} error={fields?.category} />
      <Field
        label="Public name"
        hint="Buyers see this name beside your listings."
        name="display_name"
        defaultValue={user.full_name}
        maxLength={120}
        error={fields?.display_name}
      />
      <Field
        label={isBusiness ? "Registered name of the business" : "Legal name"}
        hint="As on your documents. Only KWELI sees it."
        name="legal_name"
        maxLength={120}
        error={fields?.legal_name}
      />
      {isBusiness && (
        <Field
          label="Registration number of the business"
          hint="Only KWELI sees it."
          name="registration_number"
          maxLength={60}
          error={fields?.registration_number}
        />
      )}
      <Field
        label="Contact email"
        hint="Only KWELI sees it."
        name="contact_email"
        type="email"
        autoComplete="email"
        defaultValue={user.email}
        error={fields?.contact_email}
      />
      <Field
        label="Contact phone"
        hint="Only KWELI sees it."
        name="contact_phone"
        type="tel"
        autoComplete="tel"
        defaultValue={user.phone ?? ""}
        error={fields?.contact_phone}
      />
      <TextAreaField label="About you (optional)" hint="Buyers see this." name="bio" maxLength={1000} error={fields?.bio} />
      <Button disabled={busy}>{busy ? "Creating profile" : "Create seller profile"}</Button>
    </form>
  );
}
