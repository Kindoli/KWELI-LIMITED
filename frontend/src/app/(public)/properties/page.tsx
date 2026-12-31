import type { Metadata } from "next";
import { ComingSoon } from "@/components/layout/ComingSoon";

export const metadata: Metadata = { title: "Search properties" };

export default function PropertiesPage() {
  return <ComingSoon title="Search properties">Search opens once the first listings have been reviewed.</ComingSoon>;
}
