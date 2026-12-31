"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { textLink } from "@/components/layout/FormPage";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogDescription, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { TextAreaField } from "@/components/ui/field";
import { FormMessage } from "@/components/ui/form-message";
import { STATUSES } from "@/features/properties/labels";
import { send, type Listing, type ListingStatus } from "@/lib/api-client";
import { textOf } from "@/lib/form-values";
import { formatDate } from "@/lib/format";
import { goTo } from "@/lib/navigation";
import { useAction, useForm } from "@/lib/use-form";

const MEANINGS: Record<ListingStatus, string> = {
  draft: "Only you can see it.",
  submitted: "KWELI is reviewing it. You cannot change it until we answer.",
  changes_requested: "Please correct what the reviewer asked for, then send it again.",
  published: "Buyers can see it.",
  paused: "Buyers cannot see it.",
  under_offer: "Buyers can see it, with a note that you accepted an offer.",
  sold: "Buyers can still see it for 30 days, marked as sold.",
  withdrawn: "It is closed.",
  expired: "Buyers cannot see it, because its time ended. Publish it again if the property is still for sale.",
  rejected: "KWELI did not accept it. You can turn it into a draft and correct it.",
};

type Change = { to: ListingStatus; label: string };
/** Changes that one press makes, because one more press reverses them. */
const CHANGES: Partial<Record<ListingStatus, Change[]>> = {
  published: [
    { to: "paused", label: "Pause" },
    { to: "under_offer", label: "Mark as under offer" },
  ],
  paused: [{ to: "published", label: "Publish again" }],
  under_offer: [{ to: "published", label: "Offer fell through" }],
  expired: [{ to: "published", label: "Still for sale" }],
  rejected: [{ to: "draft", label: "Turn into a draft" }],
};
const CAN_SELL: ListingStatus[] = ["published", "under_offer"];
const CAN_WITHDRAW: ListingStatus[] = ["changes_requested", "published", "paused", "expired"];

export function StatusPanel({ listing }: { listing: Listing }) {
  const router = useRouter();
  const { run, busy, problem } = useAction();
  const { status } = listing;
  const latest = listing.status_history.findLast((change) => change.to_status === status);
  const change = (to: ListingStatus) =>
    run(async () => {
      await send("PATCH", `/properties/${listing.id}/status`, { status: to });
      router.refresh();
    });

  return (
    <section aria-label="State of the listing" className="grid gap-3 rounded border border-green-900/20 bg-white p-5">
      <p>
        <strong>{STATUSES[status]}.</strong> {listing.staff_hold ? "KWELI paused this listing. Please contact us." : MEANINGS[status]}
      </p>
      {latest?.reason && <p className="break-words">Note: {latest.reason}</p>}
      {CAN_SELL.includes(status) && listing.slug && (
        <p>
          <Link href={`/property/${listing.slug}`} className={textLink}>
            See the public page
          </Link>
        </p>
      )}
      <FormMessage problem={problem} success={undefined} />
      <div className="flex flex-wrap gap-3 empty:hidden">
        {!listing.staff_hold &&
          CHANGES[status]?.map((option) => (
            <Button key={option.to} variant="outline" disabled={busy} onClick={() => change(option.to)}>
              {option.label}
            </Button>
          ))}
        {CAN_SELL.includes(status) && <CloseDialog listing={listing} to="sold" />}
        {CAN_WITHDRAW.includes(status) && <CloseDialog listing={listing} to="withdrawn" />}
        {status === "draft" && <DeleteDialog listing={listing} />}
      </div>
      {listing.status_history.length > 1 && (
        <details>
          <summary className="min-h-11 cursor-pointer content-center text-sm font-semibold">History</summary>
          <ol className="grid gap-2 text-sm">
            {listing.status_history.map((change) => (
              <li key={change.changed_at} className="break-words">
                {formatDate(change.changed_at)}: {STATUSES[change.to_status]}
                {change.reason && `. ${change.reason}`}
              </li>
            ))}
          </ol>
        </details>
      )}
    </section>
  );
}

const CLOSING = {
  sold: {
    button: "Mark as sold",
    title: "Is it sold?",
    text: "The listing closes and stays visible as sold for 30 days. You cannot open it again.",
    confirm: "Yes, it is sold",
  },
  withdrawn: {
    button: "Withdraw",
    title: "Withdraw this listing?",
    text: "The listing closes and buyers no longer see it. You cannot open it again. If you only need a break, pause it.",
    confirm: "Withdraw listing",
  },
};

function CloseDialog({ listing, to }: { listing: Listing; to: keyof typeof CLOSING }) {
  const router = useRouter();
  const [open, setOpen] = useState(false);
  const words = CLOSING[to];
  const { formProps, busy, problem, success } = useForm(async (data) => {
    await send("PATCH", `/properties/${listing.id}/status`, { status: to, reason: textOf(data, "reason") });
    setOpen(false);
    router.refresh();
  });
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button variant="outline">{words.button}</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogTitle className="pr-10 text-xl font-semibold">{words.title}</DialogTitle>
        <DialogDescription className="mt-3 leading-relaxed">{words.text}</DialogDescription>
        <form {...formProps} className="mt-5 grid gap-5">
          <FormMessage problem={problem} success={success} />
          {to === "withdrawn" && <TextAreaField label="Why?" name="reason" maxLength={500} error={problem?.fields.reason} />}
          <Button variant="secondary" disabled={busy}>
            {words.confirm}
          </Button>
        </form>
      </DialogContent>
    </Dialog>
  );
}

function DeleteDialog({ listing }: { listing: Listing }) {
  const { run, busy, problem } = useAction();
  const remove = () =>
    run(async () => {
      await send("DELETE", `/properties/${listing.id}`);
      goTo("/seller/listings");
    });
  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button variant="outline">Delete draft</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogTitle className="pr-10 text-xl font-semibold">Delete this draft?</DialogTitle>
        <DialogDescription className="mt-3 leading-relaxed">Its text, photographs and documents are removed for good.</DialogDescription>
        <div className="mt-5 grid gap-5">
          <FormMessage problem={problem} success={undefined} />
          <Button variant="secondary" disabled={busy} onClick={remove}>
            Delete draft
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}
