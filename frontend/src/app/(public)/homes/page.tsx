import type { Metadata } from "next";
import { ComingSoon } from "@/components/layout/ComingSoon";

export const metadata: Metadata = { title: "Homes for sale in Uganda" };

export default function HomesPage() {
  return <ComingSoon title="Homes for sale in Uganda">Homes appear here once the first ones have been reviewed.</ComingSoon>;
}
