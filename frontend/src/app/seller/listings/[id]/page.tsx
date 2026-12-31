import type { Metadata } from "next";
import Link from "next/link";
import { textLink } from "@/components/layout/FormPage";
import { DocumentsSection } from "@/features/listings/DocumentsSection";
import { FactsStep } from "@/features/listings/FactsStep";
import { ListingSummary } from "@/features/listings/ListingSummary";
import { LocationStep } from "@/features/listings/LocationStep";
import { OwnershipStep } from "@/features/listings/OwnershipStep";
import { PhotosStep } from "@/features/listings/PhotosStep";
import { PriceStep } from "@/features/listings/PriceStep";
import { ReviewStep } from "@/features/listings/ReviewStep";
import { StatusPanel } from "@/features/listings/StatusPanel";
import { StepNav } from "@/features/listings/StepNav";
import { isEditable, isStep, isUnfinished, steps, type StepId } from "@/features/listings/steps";
import { TypeStep } from "@/features/listings/TypeStep";
import type { Listing } from "@/lib/api-client";
import { getDistricts, getMyListing, getPlaces, getReference, requireSeller } from "@/lib/api-server";

export const metadata: Metadata = { title: "Edit listing" };

export default async function ListingPage({ params, searchParams }: PageProps<"/seller/listings/[id]">) {
  const [{ id }, { step: asked }] = await Promise.all([params, searchParams]);
  await requireSeller(`/seller/listings/${id}`);
  const listing = await getMyListing(id);
  const step = isStep(asked) ? asked : isUnfinished(listing.status) ? "facts" : "review";
  return (
    <div className="mx-auto w-full max-w-5xl px-4 py-12 md:px-8 md:py-16">
      <Link href="/seller/listings" className={textLink}>
        Back to my listings
      </Link>
      <h1 className="mt-4 break-words font-display text-4xl font-semibold text-balance text-green-900">{listing.title ?? "Untitled draft"}</h1>
      <p className="mt-2 text-ink-600">{listing.reference}</p>
      <div className="mt-6">
        <StatusPanel listing={listing} />
      </div>
      {isEditable(listing.status) ? (
        <div className="mt-8 grid grid-cols-[minmax(0,1fr)] gap-8 md:grid-cols-[15rem_minmax(0,1fr)]">
          <StepNav listing={listing} current={step} />
          <div>
            <h2 className="mb-5 font-display text-3xl font-semibold text-green-900">
              {steps.find((item) => item.id === step)?.label}
            </h2>
            <Step key={step} step={step} listing={listing} />
          </div>
        </div>
      ) : (
        <div className="mt-8">
          <ListingSummary listing={listing} />
        </div>
      )}
    </div>
  );
}

async function Step({ step, listing }: { step: StepId; listing: Listing }) {
  switch (step) {
    case "type":
      return <TypeStep listing={listing} categories={(await getReference()).categories} />;
    case "facts":
      return <FactsStep listing={listing} amenities={(await getReference()).amenities} />;
    case "location": {
      const [districts, places] = await Promise.all([getDistricts(), getPlaces()]);
      return <LocationStep listing={listing} districts={districts} places={places} />;
    }
    case "price":
      return <PriceStep listing={listing} />;
    case "photos":
      return <PhotosStep listing={listing} limits={(await getReference()).limits} />;
    case "ownership":
      return (
        <>
          <OwnershipStep listing={listing} />
          <DocumentsSection listing={listing} />
        </>
      );
    case "review":
      return <ReviewStep listing={listing} />;
  }
}
