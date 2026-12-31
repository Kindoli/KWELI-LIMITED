import type { Metadata } from "next";
import { ComingSoon } from "@/components/layout/ComingSoon";

export const metadata: Metadata = { title: "Land for sale in Uganda" };

export default function LandPage() {
  return <ComingSoon title="Land for sale in Uganda">Land listings appear here once the first ones have been reviewed.</ComingSoon>;
}
