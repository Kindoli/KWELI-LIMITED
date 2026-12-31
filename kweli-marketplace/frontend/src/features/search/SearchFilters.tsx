"use client";

import { useRouter } from "next/navigation";
import { useEffect, useRef, useState, useTransition, type FormEvent } from "react";
import { Button } from "@/components/ui/button";
import { CheckboxField, ChoiceField, Field, SelectField } from "@/components/ui/field";
import { TENURES, toChoices, UNITS } from "@/features/properties/labels";
import { statuses } from "@/features/verification/statuses";
import { formatMoney } from "@/lib/format";
import type { Choices } from "./chips";
import { parseFilters, toAddress, type Filters } from "./filters";

type Props = {
  base: string;
  filters: Filters;
  /** What the page itself decides, such as land on /land. Its questions are not asked. */
  fixed: Partial<Filters>;
  choices: Choices;
  activeCount: number;
};

export function SearchFilters({ base, filters, activeCount, ...rest }: Props) {
  const router = useRouter();
  const [isOpen, setIsOpen] = useState(false);
  const [isLoading, startTransition] = useTransition();
  const wasSent = useRef(false);
  const address = toAddress(base, filters);

  // When the new results are here, move the keyboard and screen reader to them
  useEffect(() => {
    if (wasSent.current && !isLoading) document.getElementById("results")?.focus();
    if (!isLoading) wasSent.current = false;
  }, [address, isLoading]);

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const raw = Object.fromEntries([...new Set(data.keys())].map((name) => [name, data.getAll(name).map(String)]));
    wasSent.current = true;
    setIsOpen(false);
    startTransition(() => router.push(toAddress(base, { ...parseFilters(raw), sort: filters.sort })));
  }

  return (
    <div>
      <Button variant="outline" className="w-full lg:hidden" aria-expanded={isOpen} aria-controls="filters" onClick={() => setIsOpen(!isOpen)}>
        {isOpen ? "Hide filters" : activeCount > 0 ? `Filters (${activeCount})` : "Filters"}
      </Button>
      {/* Without JavaScript the browser sends the form itself, and the page reads the same names.
          The key makes a new form when the address changes, so the boxes always show the current search. */}
      <form
        id="filters"
        key={address}
        action={base}
        role="search"
        aria-label="Filter properties"
        onSubmit={onSubmit}
        className={`${isOpen ? "grid" : "hidden"} mt-4 gap-5 rounded border border-green-900/20 bg-white p-5 lg:mt-0 lg:grid`}
      >
        <Questions filters={filters} {...rest} />
        <Button disabled={isLoading}>{isLoading ? "Searching" : "Show properties"}</Button>
      </form>
    </div>
  );
}

const typedMoney = (amount?: string) => (amount ? formatMoney(amount, "").trim() : "");
const kinds = [
  { value: "", label: "Land and homes" },
  { value: "land", label: "Land" },
  { value: "home", label: "Homes" },
];

function Questions({ filters, fixed, choices }: Pick<Props, "filters" | "fixed" | "choices">) {
  const [kind, setKind] = useState<string>(filters.kind ?? "");
  const shownKind = fixed.kind ?? kind;
  const suits = (option: string) => !shownKind || option === shownKind || option === "both";
  const more = filters.category.length + filters.tenure.length + filters.status.length + filters.amenities.length;
  return (
    <>
      <Field label="Words" name="q" type="search" maxLength={100} placeholder="Lake view, KW-P-000123" defaultValue={filters.q ?? ""} />
      {!fixed.kind && <ChoiceField legend="What?" name="kind" choices={kinds} value={kind} onChange={setKind} />}
      {!fixed.location && <PlaceField filters={filters} choices={choices} />}
      <fieldset className="grid grid-cols-2 gap-3">
        <legend className="sr-only">Price</legend>
        <Field label="Lowest price" name="price_min" inputMode="numeric" defaultValue={typedMoney(filters.price_min)} />
        <Field label="Highest price" name="price_max" inputMode="numeric" defaultValue={typedMoney(filters.price_max)} />
        <div className="col-span-2">
          <SelectField label="Currency" name="currency" defaultValue={filters.currency}>
            <option value="UGX">UGX, Uganda shillings</option>
            <option value="USD">USD, US dollars</option>
          </SelectField>
        </div>
      </fieldset>
      {shownKind !== "land" && (
        <div className="grid grid-cols-2 gap-3">
          <RoomsField label="Bedrooms" name="bedrooms_min" value={filters.bedrooms_min} />
          <RoomsField label="Bathrooms" name="bathrooms_min" value={filters.bathrooms_min} />
        </div>
      )}
      <fieldset className="grid grid-cols-2 gap-3">
        <legend className="sr-only">Size of the land</legend>
        <Field label="Least land" name="land_min" inputMode="decimal" defaultValue={filters.land_min ?? ""} />
        <Field label="Most land" name="land_max" inputMode="decimal" defaultValue={filters.land_max ?? ""} />
        <div className="col-span-2">
          <SelectField label="Unit" name="land_unit" defaultValue={filters.land_unit}>
            {toChoices(UNITS).map((unit) => (
              <option key={unit.value} value={unit.value}>
                {unit.label}
              </option>
            ))}
          </SelectField>
        </div>
      </fieldset>
      <details open={more > 0}>
        <summary className="min-h-11 cursor-pointer content-center font-semibold">Type, tenure, checks and more</summary>
        <div className="mt-2 grid gap-5">
          <Checkboxes
            legend="Type"
            name="category"
            chosen={filters.category}
            options={choices.reference.categories.filter((option) => suits(option.kind)).map((option) => [option.code, option.name])}
          />
          <Checkboxes legend="Land held as" name="tenure" chosen={filters.tenure} options={Object.entries(TENURES)} />
          <Checkboxes legend="Current checks" name="status" chosen={filters.status} options={statuses.map((status) => [status.code, status.name])} />
          <Checkboxes
            legend="It has"
            name="amenities"
            chosen={filters.amenities}
            options={choices.reference.amenities.filter((option) => suits(option.applies_to)).map((option) => [option.code, option.name])}
          />
        </div>
      </details>
    </>
  );
}

function PlaceField({ filters, choices: { places, districts } }: Pick<Props, "filters" | "choices">) {
  const withPlaces = districts.filter((district) => places.some((place) => place.district === district.name));
  const others = districts.filter((district) => !withPlaces.includes(district));
  const value = filters.location[0] ?? (filters.district[0] ? `district/${filters.district[0]}` : "");
  return (
    <SelectField label="Where?" name="place" defaultValue={value}>
      <option value="">Anywhere in Uganda</option>
      {withPlaces.map((district) => (
        <optgroup key={district.slug} label={district.name}>
          <option value={`district/${district.slug}`}>All of {district.name}</option>
          {places
            .filter((place) => place.district === district.name)
            .map((place) => (
              <option key={place.slug} value={place.slug}>
                {place.name}
              </option>
            ))}
        </optgroup>
      ))}
      <optgroup label="Other districts">
        {others.map((district) => (
          <option key={district.slug} value={`district/${district.slug}`}>
            {district.name}
          </option>
        ))}
      </optgroup>
    </SelectField>
  );
}

function RoomsField({ label, name, value }: { label: string; name: string; value?: string }) {
  const options = ["1", "2", "3", "4", "5", "6"];
  if (value && !options.includes(value)) options.push(value);
  return (
    <SelectField label={label} name={name} defaultValue={value ?? ""}>
      <option value="">Any</option>
      {options.map((count) => (
        <option key={count} value={count}>
          {count} or more
        </option>
      ))}
    </SelectField>
  );
}

function Checkboxes({ legend, name, chosen, options }: { legend: string; name: string; chosen: string[]; options: [string, string][] }) {
  return (
    <fieldset>
      <legend className="text-sm font-semibold">{legend}</legend>
      <div className="mt-1">
        {options.map(([value, label]) => (
          <CheckboxField key={value} label={label} name={name} value={value} defaultChecked={chosen.includes(value)} />
        ))}
      </div>
    </fieldset>
  );
}
