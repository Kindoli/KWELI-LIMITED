import type { Metadata } from "next";
import { PageIntro } from "@/components/layout/PageIntro";
import { parseFilters } from "@/features/search/filters";
import { listMetadata } from "@/features/search/metadata";
import { SearchResults } from "@/features/search/SearchResults";

type Props = PageProps<"/properties">;

export async function generateMetadata({ searchParams }: Props): Promise<Metadata> {
  return listMetadata("/properties", parseFilters(await searchParams), {
    title: "Land and Homes for Sale in Uganda",
    description: "Search land and homes by place, price and size. See what was checked, by whom and when.",
  });
}

export default async function PropertiesPage({ searchParams }: Props) {
  return (
    <>
      <PageIntro title="Land and homes for sale" />
      <SearchResults base="/properties" filters={parseFilters(await searchParams)} />
    </>
  );
}
