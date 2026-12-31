import type { Metadata } from "next";
import { PageIntro } from "@/components/layout/PageIntro";
import { parseFilters } from "@/features/search/filters";
import { listMetadata } from "@/features/search/metadata";
import { SearchResults } from "@/features/search/SearchResults";

type Props = PageProps<"/land">;

export async function generateMetadata({ searchParams }: Props): Promise<Metadata> {
  return listMetadata("/land", parseFilters(await searchParams), {
    title: "Land for Sale in Uganda",
    description: "Plots and acreage in Uganda, with prices, tenure, and the date of every check.",
  });
}

// General information. A Ugandan lawyer should review it before launch.
const tenures = [
  ["Freehold", "The owner holds the land without an end date."],
  ["Leasehold", "The holder has the land for a fixed number of years, on agreed conditions. Ask how many years are left."],
  ["Mailo", "Found mostly in Buganda and held without an end date. Other people may have rights to live on or use the land."],
  ["Customary", "Held under the customs of the area, often without a certificate of title."],
] as const;

export default async function LandPage({ searchParams }: Props) {
  return (
    <>
      <PageIntro title="Land for sale in Uganda">
        <details>
          <summary className="min-h-11 cursor-pointer content-center font-semibold text-champagne-300">How land is held in Uganda</summary>
          <dl className="mt-3 grid gap-4 text-base">
            {tenures.map(([name, text]) => (
              <div key={name}>
                <dt className="font-semibold text-white">{name}</dt>
                <dd>{text}</dd>
              </div>
            ))}
          </dl>
          <p className="mt-4 text-base">This is general information. Ask your own advocate about the land you want.</p>
        </details>
      </PageIntro>
      <SearchResults base="/land" filters={parseFilters({ ...(await searchParams), kind: undefined })} fixed={{ kind: "land" }} />
    </>
  );
}
