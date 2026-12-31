import type { Metadata } from "next";
import { ComingSoon } from "@/components/layout/ComingSoon";

export const metadata: Metadata = { title: "Luxury homes in Uganda" };

export default function LuxuryHomesPage() {
  return <ComingSoon title="Luxury homes in Uganda">Luxury homes appear here once the first ones have been reviewed.</ComingSoon>;
}
