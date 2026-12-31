import Link from "next/link";

/** Shown until launch, so nobody mistakes sample content for real listings. Remove in Phase 12. */
export function PreviewNotice() {
  return (
    <aside aria-label="Preview notice" className="bg-champagne-300 px-4 py-2 text-center text-sm text-green-950">
      Development preview. All listings are samples.{" "}
      <Link href="/status" className="font-semibold underline">
        System status
      </Link>
    </aside>
  );
}
