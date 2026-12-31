import { X } from "lucide-react";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Pagination } from "@/components/ui/pagination";
import { PropertyCard } from "@/features/properties/PropertyCard";
import { getDistricts, getPlaces, getReference, searchProperties } from "@/lib/api-server";
import { cn } from "@/lib/cn";
import { listChips, type Chip } from "./chips";
import { toAddress, toApiQuery, type Filters } from "./filters";
import { SearchFilters } from "./SearchFilters";
import { SortSelect } from "./SortSelect";

type Props = {
  base: string;
  filters: Filters;
  fixed?: Partial<Filters>;
  /** Fewer, larger cards */
  isWide?: boolean;
};

/** Filters on the left and listings on the right. Every page that lists properties uses it. */
export async function SearchResults({ base, filters, fixed = {}, isWide = false }: Props) {
  const [found, reference, places, districts] = await Promise.all([
    searchProperties(toApiQuery({ ...filters, ...fixed })),
    getReference(),
    getPlaces(),
    getDistricts(),
  ]);
  const choices = { reference, places, districts };
  const chips = listChips(filters, choices);
  const link = (page: number) => toAddress(base, { ...filters, page });
  // Paid listings stand first on the first page, always with their label, and are not repeated below
  const featured = filters.page === 1 ? found.featured : [];
  const others = found.items.filter((item) => !featured.some((promoted) => promoted.id === item.id));
  const listings = [...featured, ...others];
  const priceNote = (filters.price_min || filters.price_max) && `Only prices in ${filters.currency} are compared.`;

  return (
    <div className="mx-auto grid w-full max-w-7xl grid-cols-[minmax(0,1fr)] gap-8 px-4 py-8 md:px-8 md:py-12 lg:grid-cols-[19rem_minmax(0,1fr)]">
      <SearchFilters base={base} filters={filters} fixed={fixed} choices={choices} activeCount={chips.length} />
      <div>
        <div className="flex flex-wrap items-end justify-between gap-4">
          <h2 id="results" tabIndex={-1} className="text-xl font-semibold outline-none">
            {found.total === 1 ? "1 property" : `${found.total.toLocaleString("en-GB")} properties`}
          </h2>
          {found.total > 1 && <SortSelect key={toAddress(base, filters)} base={base} filters={filters} />}
        </div>
        <Chips chips={chips} base={base} />
        {priceNote && <p className="mt-3 text-sm text-ink-600">{priceNote}</p>}
        {listings.length > 0 ? (
          <ul className={cn("mt-6 grid gap-6 md:grid-cols-2", !isWide && "xl:grid-cols-3")}>
            {listings.map((property) => (
              <li key={property.id}>
                <PropertyCard property={property} />
              </li>
            ))}
          </ul>
        ) : (
          <NothingFound chips={chips} base={base} filters={filters} total={found.total} />
        )}
        <Pagination page={filters.page} pages={Math.ceil(found.total / found.page_size)} link={link} />
      </div>
    </div>
  );
}

function Chips({ chips, base }: { chips: Chip[]; base: string }) {
  if (chips.length === 0) return null;
  return (
    <ul aria-label="Active filters" className="mt-4 flex flex-wrap gap-2">
      {chips.map((chip) => (
        <li key={chip.label}>
          <Link
            href={toAddress(base, chip.without)}
            className="inline-flex min-h-11 items-center gap-2 break-words rounded border border-green-900/30 bg-white px-3 text-sm hover:border-green-900"
          >
            <span className="sr-only">Remove filter: </span>
            {chip.label}
            <X aria-hidden className="size-4 shrink-0" />
          </Link>
        </li>
      ))}
      <li>
        <Link href={base} className="inline-flex min-h-11 items-center px-2 text-sm font-semibold text-bronze-700 underline underline-offset-2">
          Remove all
        </Link>
      </li>
    </ul>
  );
}

function NothingFound({ chips, base, filters, total }: { chips: Chip[]; base: string; filters: Filters; total: number }) {
  const last = chips.at(-1);
  // Offered only when the first button would leave a price behind
  const isPriced = last && (last.without.price_min || last.without.price_max);
  if (total > 0) {
    return (
      <Notice title="There is nothing on this page.">
        <Button asChild variant="secondary">
          <Link href={toAddress(base, { ...filters, page: 1 })}>Go to the first page</Link>
        </Button>
      </Notice>
    );
  }
  if (!last) return <Notice title="No properties are listed here yet." />;
  return (
    <Notice title="No properties match." text="Try fewer filters, or a wider price.">
      <Button asChild variant="secondary">
        <Link href={toAddress(base, last.without)}>Remove “{last.label.replace(/[“”]/g, "")}”</Link>
      </Button>
      {isPriced && (
        <Button asChild variant="outline">
          <Link href={toAddress(base, { ...filters, price_min: undefined, price_max: undefined, page: 1 })}>Any price</Link>
        </Button>
      )}
    </Notice>
  );
}

function Notice({ title, text, children }: { title: string; text?: string; children?: React.ReactNode }) {
  return (
    <div className="mt-6 rounded border border-green-900/20 bg-white p-6">
      <p className="text-lg font-semibold">{title}</p>
      {text && <p className="mt-2">{text}</p>}
      {children && <div className="mt-5 flex flex-wrap gap-3">{children}</div>}
    </div>
  );
}
