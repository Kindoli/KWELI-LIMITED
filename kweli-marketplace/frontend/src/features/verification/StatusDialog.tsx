import { Dialog, DialogContent, DialogDescription, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { LIMITATION_TEXT, type statuses } from "./statuses";

/** Opens the full meaning of one status, including what it does not mean. */
export function StatusDialog({ status }: { status: (typeof statuses)[number] }) {
  return (
    <Dialog>
      <DialogTrigger
        aria-label={`What this means: ${status.name}`}
        className="inline-flex min-h-11 items-center text-sm font-semibold text-champagne-300 underline underline-offset-4"
      >
        What this means
      </DialogTrigger>
      <DialogContent>
        <DialogTitle className="pr-10 font-display text-3xl font-semibold text-green-900">{status.name}</DialogTitle>
        <DialogDescription className="mt-3 leading-relaxed">{status.means}</DialogDescription>
        <dl className="mt-5 space-y-4 border-t border-green-900/15 pt-5">
          <div>
            <dt className="font-semibold">What it does not mean</dt>
            <dd className="mt-1 leading-relaxed">{status.doesNotMean}</dd>
          </div>
          <div>
            <dt className="font-semibold">How long it lasts</dt>
            <dd className="mt-1">{status.valid}</dd>
          </div>
        </dl>
        <p className="mt-5 text-sm leading-relaxed text-ink-600">{LIMITATION_TEXT}</p>
      </DialogContent>
    </Dialog>
  );
}
