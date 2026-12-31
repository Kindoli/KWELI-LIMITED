import { Button } from "@/components/ui/button";

const PRICES = [
  ["50000000", "UGX 50 million"],
  ["100000000", "UGX 100 million"],
  ["200000000", "UGX 200 million"],
  ["500000000", "UGX 500 million"],
  ["1000000000", "UGX 1 billion"],
  ["3000000000", "UGX 3 billion"],
] as const;

const field = "min-h-12 w-full rounded border border-green-900/30 bg-white px-3 text-base text-green-950";

/**
 * A plain HTML form. The browser turns the fields into an address such as /properties?kind=land&q=Kira,
 * using the same names as the API. It works before any JavaScript loads.
 */
export function SearchBar() {
  return (
    <form action="/properties" role="search" aria-label="Properties" className="rounded bg-white p-4 text-green-950 md:p-5">
      <fieldset className="flex gap-6">
        <legend className="sr-only">What are you looking for?</legend>
        {[
          ["land", "Land"],
          ["home", "Homes"],
        ].map(([value, label], index) => (
          <label key={value} className="flex min-h-11 items-center gap-2 font-medium">
            <input type="radio" name="kind" value={value} defaultChecked={index === 0} className="size-5 accent-green-900" />
            {label}
          </label>
        ))}
      </fieldset>
      <div className="mt-2 grid items-end gap-3 md:grid-cols-[1.5fr_1fr_auto]">
        <label className="text-sm font-medium">
          Where?
          <input type="search" name="q" maxLength={100} placeholder="Kira, Entebbe, Kololo" className={`${field} mt-1 placeholder:text-ink-600`} />
        </label>
        <label className="text-sm font-medium">
          Highest price
          <select name="price_max" defaultValue="" className={`${field} mt-1`}>
            <option value="">Any price</option>
            {PRICES.map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <Button type="submit" className="min-h-12 px-8 text-base">
          Search
        </Button>
      </div>
    </form>
  );
}
