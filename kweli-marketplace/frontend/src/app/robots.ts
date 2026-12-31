import type { MetadataRoute } from "next";
import { connection } from "next/server";
import { siteUrl } from "@/lib/site";

/** Tells search engines what to leave alone. It protects nothing: private pages check the login themselves. */
export default async function robots(): Promise<MetadataRoute.Robots> {
  await connection(); // the address is known only when the site runs
  return {
    rules: { userAgent: "*", disallow: ["/account", "/seller/", "/partner", "/admin", "/api/"] },
    sitemap: new URL("/sitemap.xml", siteUrl()).href,
  };
}
