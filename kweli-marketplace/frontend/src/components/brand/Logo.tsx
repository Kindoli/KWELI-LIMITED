import Image from "next/image";
import { cn } from "@/lib/cn";

/** The word KWELI, traced from the supplied logo. For dark backgrounds only. */
export function Wordmark({ className }: { className?: string }) {
  return (
    <Image src="/brand/kweli-wordmark.svg" alt="KWELI" width={4404} height={789} unoptimized className={cn("h-6 w-auto", className)} />
  );
}

/** The full emblem, traced from the supplied logo. Decorative, so screen readers skip it. */
export function Emblem({ className }: { className?: string }) {
  return (
    <Image src="/brand/kweli-emblem.svg" alt="" width={4475} height={1888} unoptimized loading="eager" className={cn("h-auto w-full", className)} />
  );
}
