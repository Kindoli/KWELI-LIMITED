"use client";

import { useRouter } from "next/navigation";
import { useTransition } from "react";
import { SelectField } from "@/components/ui/field";
import { SORTS, toAddress, type Filters, type Sort } from "./filters";

export function SortSelect({ base, filters }: { base: string; filters: Filters }) {
  const router = useRouter();
  const [isLoading, startTransition] = useTransition();
  const options = (Object.keys(SORTS) as Sort[]).filter((sort) => sort !== "relevance" || filters.q);
  return (
    <SelectField
      label="Sort by"
      value={filters.sort ?? (filters.q ? "relevance" : "newest")}
      disabled={isLoading}
      onChange={(event) => {
        const sort = event.target.value as Sort;
        startTransition(() => router.push(toAddress(base, { ...filters, sort, page: 1 }), { scroll: false }));
      }}
    >
      {options.map((sort) => (
        <option key={sort} value={sort}>
          {SORTS[sort]}
        </option>
      ))}
    </SelectField>
  );
}
