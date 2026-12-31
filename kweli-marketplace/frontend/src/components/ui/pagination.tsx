import Link from "next/link";
import { Button } from "./button";

type Props = { page: number; pages: number; link: (page: number) => string };

/** Links to the pages before and after. The API shows at most 50 pages, so that nobody copies the whole catalogue. */
export function Pagination({ page, pages, link }: Props) {
  const last = Math.min(pages, 50);
  if (last <= 1) return null;
  return (
    <nav aria-label="Pages" className="mt-10 flex flex-wrap items-center gap-4">
      {page > 1 && (
        <Button asChild variant="outline">
          <Link href={link(page - 1)} rel="prev">
            Previous
          </Link>
        </Button>
      )}
      <p>
        Page {page} of {last}
      </p>
      {page < last && (
        <Button asChild variant="outline">
          <Link href={link(page + 1)} rel="next">
            Next
          </Link>
        </Button>
      )}
    </nav>
  );
}
