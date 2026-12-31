import type { Metadata } from "next";
import localFont from "next/font/local";
import { connection } from "next/server";
import type { ReactNode } from "react";
import { siteUrl } from "@/lib/site";
import "./globals.css";

// Fonts are stored in the project, so visitors' browsers never contact a font company.
const inter = localFont({ src: "../fonts/inter-latin-wght-normal.woff2", variable: "--font-inter", weight: "100 900" });
const cormorant = localFont({
  src: [
    { path: "../fonts/cormorant-garamond-latin-wght-normal.woff2", style: "normal", weight: "300 700" },
    { path: "../fonts/cormorant-garamond-latin-wght-italic.woff2", style: "italic", weight: "300 700" },
  ],
  variable: "--font-cormorant",
});

/** Made for each visit, because the address of the site is known only when it runs, not when it is built. */
export async function generateMetadata(): Promise<Metadata> {
  await connection();
  return { ...metadata, metadataBase: new URL(siteUrl()) };
}

const metadata: Metadata = {
  title: { default: "Land and Homes in Uganda, KWELI", template: "%s, KWELI" },
  description: "Discover land and homes in Uganda. See what was checked, by whom and when.",
  robots: { index: false, follow: false }, // removed when the site launches
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className={`${inter.variable} ${cormorant.variable}`}>
      <body>{children}</body>
    </html>
  );
}
