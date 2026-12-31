import type { Metadata } from "next";
import { PageIntro } from "@/components/layout/PageIntro";
import { parseFilters } from "@/features/search/filters";
import { listMetadata } from "@/features/search/metadata";
import { SearchResults } from "@/features/search/SearchResults";

type Props = PageProps<"/homes/luxury">;

export async function generateMetadata({ searchParams }: Props): Promise<Metadata> {
  return listMetadata("/homes/luxury", parseFilters(await searchParams), {
    title: "Luxury Homes in Uganda",
    description: "Villas and large homes in Uganda, chosen by KWELI. See what was checked, by whom and when.",
  });
}

export default async function LuxuryHomesPage({ searchParams }: Props) {
  const filters = parseFilters({ ...(await searchParams), kind: undefined, is_luxury: undefined });
  return (
    <>
      <PageIntro title="Luxury homes in Uganda" />
      <SearchResults base="/homes/luxury" filters={filters} fixed={{ kind: "home", is_luxury: true }} isWide />
    </>
  );
}
