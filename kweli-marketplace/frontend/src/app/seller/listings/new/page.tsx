import type { Metadata } from "next";
import { FormPage } from "@/components/layout/FormPage";
import { NewListingForm } from "@/features/listings/NewListingForm";
import { getReference, requireSeller } from "@/lib/api-server";

export const metadata: Metadata = { title: "Add a property" };

export default async function NewListingPage() {
  const [{ sellers }, reference] = await Promise.all([requireSeller("/seller/listings/new"), getReference()]);
  return (
    <FormPage title="Add a property" intro="We save a draft after each step, so you can stop and come back.">
      <NewListingForm sellers={sellers} categories={reference.categories} />
    </FormPage>
  );
}
