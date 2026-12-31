"use client";

import { X } from "lucide-react";
import { Dialog as RadixDialog } from "radix-ui";
import type { ComponentProps } from "react";
import { cn } from "@/lib/cn";

// Radix handles the difficult parts: keeping the keyboard inside, closing on Escape, returning focus.
export const Dialog = RadixDialog.Root;
export const DialogTrigger = RadixDialog.Trigger;
export const DialogClose = RadixDialog.Close;
export const DialogTitle = RadixDialog.Title;
export const DialogDescription = RadixDialog.Description;

type DialogContentProps = ComponentProps<typeof RadixDialog.Content> & { side?: "center" | "right" };

export function DialogContent({ side = "center", className, children, ...props }: DialogContentProps) {
  return (
    <RadixDialog.Portal>
      <RadixDialog.Overlay className="fixed inset-0 z-40 bg-green-950/70" />
      <RadixDialog.Content
        className={cn(
          "fixed z-50 overflow-y-auto p-6",
          side === "center" &&
            "left-1/2 top-1/2 max-h-[85dvh] w-[calc(100%-2rem)] max-w-lg -translate-x-1/2 -translate-y-1/2 rounded bg-white text-green-950",
          side === "right" && "on-dark inset-y-0 right-0 w-full max-w-sm bg-green-950 text-white",
          className,
        )}
        {...props}
      >
        {children}
        <RadixDialog.Close
          aria-label="Close"
          className="absolute right-3 top-3 flex size-11 items-center justify-center rounded"
        >
          <X aria-hidden className="size-5" />
        </RadixDialog.Close>
      </RadixDialog.Content>
    </RadixDialog.Portal>
  );
}
