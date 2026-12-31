import type { MetadataRoute } from "next";
import { getSitemap } from "@/lib/api-server";
import { siteUrl } from "@/lib/site";

const pages = ["/", "/land", "/homes", "/homes/luxury", "/how-it-works", "/verification", "/faq", "/about", "/contact"];

/** The list of pages for search engines, at /sitemap.xml. Made on each request, so a withdrawn listing leaves at once. */
export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const { properties, places } = await getSitemap();
  const address = (path: string) => new URL(path, siteUrl()).href;
  return [
    ...pages.map((path) => ({ url: address(path) })),
    ...places.map((slug) => ({ url: address(`/locations/${slug}`) })),
    ...properties.map(({ slug, changed_at }) => ({ url: address(`/property/${slug}`), lastModified: changed_at })),
  ];
}
