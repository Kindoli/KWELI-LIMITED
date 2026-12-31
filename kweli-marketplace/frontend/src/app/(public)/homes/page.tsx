import type { Metadata } from "next";
import { PageIntro } from "@/components/layout/PageIntro";
import { parseFilters } from "@/features/search/filters";
import { listMetadata } from "@/features/search/metadata";
import { SearchResults } from "@/features/search/SearchResults";

type Props = PageProps<"/homes">;

export async function generateMetadata({ searchParams }: Props): Promise<Metadata> {
  return listMetadata("/homes", parseFilters(await searchParams), {
    title: "Homes for Sale in Uganda",
    description: "Houses, apartments, townhouses and villas in Uganda, with prices and the date of every check.",
  });
}

export default async function HomesPage({ searchParams }: Props) {
  return (
    <>
      <PageIntro title="Homes for sale in Uganda" />
      <SearchResults base="/homes" filters={parseFilters({ ...(await searchParams), kind: undefined })} fixed={{ kind: "home" }} />
    </>
  );
}
