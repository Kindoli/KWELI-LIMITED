import type { Metadata } from "next";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { STATUSES } from "@/features/properties/labels";
import type { ListingItem, ListingStatus } from "@/lib/api-client";
import { getMyListings, requireSeller } from "@/lib/api-server";
import { cn } from "@/lib/cn";
import { formatDate, formatMoney } from "@/lib/format";

export const metadata: Metadata = { title: "My listings" };

export default async function MyListingsPage({ searchParams }: PageProps<"/seller/listings">) {
  const query = await searchParams;
  await requireSeller("/seller/listings");
  const status = typeof query.status === "string" && query.status in STATUSES ? (query.status as ListingStatus) : undefined;
  const page = Math.min(Math.max(Math.trunc(Number(query.page)) || 1, 1), 1000);
  const { items, total, page_size } = await getMyListings(status, page);
  const link = (to: number) => `/seller/listings?${new URLSearchParams({ ...(status && { status }), page: String(to) })}`;
  return (
    <div className="mx-auto w-full max-w-5xl px-4 py-12 md:px-8 md:py-16">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="font-display text-4xl font-semibold text-green-900">My listings</h1>
        <Button asChild>
          <Link href="/seller/listings/new">Add a property</Link>
        </Button>
      </div>
      <nav aria-label="Show listings by state" className="mt-8 flex gap-2 overflow-x-auto pb-2">
        <Filter href="/seller/listings" label="All" isCurrent={!status} />
        {(Object.keys(STATUSES) as ListingStatus[]).map((code) => (
          <Filter key={code} href={`/seller/listings?status=${code}`} label={STATUSES[code]} isCurrent={status === code} />
        ))}
      </nav>
      {items.length === 0 ? (
        <p className="mt-8">{status ? "Nothing here." : "You have no listings yet. Add your first property."}</p>
      ) : (
        <ul className="mt-6 grid gap-4">
          {items.map((item) => (
            <Row key={item.id} item={item} />
          ))}
        </ul>
      )}
      {total > page_size && (
        <nav aria-label="Pages" className="mt-8 flex items-center gap-4">
          {page > 1 && (
            <Button asChild variant="outline">
              <Link href={link(page - 1)}>Previous</Link>
            </Button>
          )}
          <p>
            Page {page} of {Math.ceil(total / page_size)}
          </p>
          {page * page_size < total && (
            <Button asChild variant="outline">
              <Link href={link(page + 1)}>Next</Link>
            </Button>
          )}
        </nav>
      )}
    </div>
  );
}

function Filter({ href, label, isCurrent }: { href: string; label: string; isCurrent: boolean }) {
  return (
    <Link
      href={href}
      aria-current={isCurrent ? "page" : undefined}
      className={cn(
        "flex min-h-11 shrink-0 items-center rounded px-4 text-sm font-semibold",
        isCurrent ? "bg-green-900 text-white" : "border border-green-900/20 bg-white",
      )}
    >
      {label}
    </Link>
  );
}

function Row({ item }: { item: ListingItem }) {
  return (
    <li className="relative grid grid-cols-[6rem_1fr] gap-4 rounded border border-green-900/20 bg-white p-3 sm:grid-cols-[9rem_1fr_auto] sm:items-center sm:p-4">
      <div className="aspect-[3/2] bg-green-900/10">
        {item.cover_image_url && (
          // eslint-disable-next-line @next/next/no-img-element -- the API already made small sizes
          <img src={item.cover_image_url} alt="" loading="lazy" className="size-full object-cover" />
        )}
      </div>
      <div className="min-w-0 text-sm">
        <h2 className="break-words text-base font-semibold">
          <Link href={`/seller/listings/${item.id}`} className="after:absolute after:inset-0">
            {item.title ?? "Untitled draft"}
          </Link>
        </h2>
        <p className="mt-1">{item.price ? formatMoney(item.price, item.currency) : "No price yet"}</p>
        <p className="text-ink-600">
          {item.reference}
          {item.location_label && `, ${item.location_label}`}
        </p>
      </div>
      <div className="col-span-2 text-sm sm:col-span-1 sm:text-right">
        <p className="font-semibold">{STATUSES[item.status]}</p>
        <p className="text-ink-600">Changed {formatDate(item.updated_at)}</p>
      </div>
    </li>
  );
}
