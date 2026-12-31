import type { Metadata } from "next";
import { hasFilters, toAddress, type Filters } from "./filters";

/** Filtered lists are endless and nearly the same, so search engines are asked to keep only the plain page. */
export function listMetadata(base: string, filters: Filters, texts: { title: string; description: string }): Metadata {
  if (hasFilters(filters) || filters.sort) {
    return { ...texts, alternates: { canonical: base }, robots: { index: false, follow: true } };
  }
  return { ...texts, alternates: { canonical: toAddress(base, filters) } };
}
