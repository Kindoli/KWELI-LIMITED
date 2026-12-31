import { cn } from "@/lib/cn";
import { statuses, type Badges } from "./statuses";

/** Checks on the property. The seller's own check is shown with the seller, never here. */
export function BadgeRow({ badges }: { badges: Badges }) {
  const current = badges.kweli_verified
    ? statuses.filter((status) => status.code === "kweli_verified")
    : statuses.filter((status) => status.code !== "seller_verified" && badges[status.code]);
  if (current.length === 0) return null;

  return (
    <ul aria-label="Current checks" className="flex flex-wrap gap-2">
      {current.map((status) => (
        <li
          key={status.code}
          className={cn(
            "border px-2 py-1 text-xs font-semibold",
            status.code === "kweli_verified"
              ? "border-gold-500 bg-gold-500 text-green-950"
              : "border-bronze-700 text-bronze-700",
          )}
        >
          {status.name}
        </li>
      ))}
    </ul>
  );
}
