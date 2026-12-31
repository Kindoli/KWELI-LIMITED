"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { textLink } from "@/components/layout/FormPage";
import { CheckboxField } from "@/components/ui/field";
import { FormMessage } from "@/components/ui/form-message";
import { ApiError, send, type Listing } from "@/lib/api-client";
import { useForm } from "@/lib/use-form";
import { ListingSummary } from "./ListingSummary";
import { isUnfinished, stepLink, stepOf } from "./steps";

export function ReviewStep({ listing }: { listing: Listing }) {
  const missing = listing.missing_items;
  const canSubmit = isUnfinished(listing.status) || listing.status === "expired";
  return (
    <div className="grid gap-8">
      {missing.length > 0 && (
        <section aria-labelledby="missing-title" className="rounded border border-gold-500 bg-white p-5">
          <h2 id="missing-title" className="text-lg font-semibold">
            Still needed
          </h2>
          <ul className="mt-2">
            {missing.map((item) => (
              <li key={item.code}>
                <Link href={stepLink(listing, stepOf(item.code))} className={`${textLink} inline-flex min-h-11 items-center`}>
                  {item.message}
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}
      <ListingSummary listing={listing} />
      {canSubmit && missing.length === 0 && <SubmitForm listing={listing} />}
    </div>
  );
}

function SubmitForm({ listing }: { listing: Listing }) {
  const router = useRouter();
  const { formProps, busy, problem, success } = useForm(async (data) => {
    if (data.get("declaration") !== "on") {
      throw new ApiError(0, "missing", "", { declaration: "Please confirm this before you send the listing." });
    }
    await send("POST", `/properties/${listing.id}/submit`, { declaration_accepted: true });
    router.refresh();
  });
  return (
    <form {...formProps} className="grid justify-items-start gap-5 border-t border-green-900/20 pt-8">
      <FormMessage problem={problem} success={success} />
      <CheckboxField
        name="declaration"
        label="What I wrote is true and complete, and I have the right to offer this property for sale."
        error={problem?.fields.declaration}
      />
      <Button disabled={busy}>{busy ? "Sending" : "Send for review"}</Button>
      <p className="text-sm text-ink-600">You cannot change the listing while KWELI reviews it.</p>
    </form>
  );
}
