import { Check } from "lucide-react";
import Link from "next/link";
import type { Listing } from "@/lib/api-client";
import { cn } from "@/lib/cn";
import { stepLink, stepOf, steps, type StepId } from "./steps";

export function StepNav({ listing, current }: { listing: Listing; current: StepId }) {
  const unfinished = new Set(listing.missing_items.map((item) => stepOf(item.code)));
  const position = steps.findIndex((step) => step.id === current) + 1;
  return (
    <nav aria-label="Steps">
      <p className="text-sm text-ink-600 md:hidden">
        Step {position} of {steps.length}
      </p>
      <ol className="mt-2 flex flex-wrap gap-1 md:mt-0 md:grid">
        {steps.map((step, index) => {
          const isDone = step.id !== "review" && !unfinished.has(step.id);
          return (
            <li key={step.id}>
              <Link
                href={stepLink(listing, step.id)}
                aria-current={step.id === current ? "step" : undefined}
                className={cn(
                  "flex min-h-11 items-center gap-3 rounded px-3 text-sm",
                  step.id === current ? "bg-green-900 font-semibold text-white" : "hover:bg-green-900/10",
                )}
              >
                <span aria-hidden className="flex w-5 justify-center">
                  {isDone ? <Check className="size-4" /> : index + 1}
                </span>
                {step.label}
                {isDone && <span className="sr-only">, complete</span>}
              </Link>
            </li>
          );
        })}
      </ol>
    </nav>
  );
}
