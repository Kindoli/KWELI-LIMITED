import type { Metadata } from "next";
import { ComingSoon } from "@/components/layout/ComingSoon";

export const metadata: Metadata = { alternates: { canonical: "/contact" }, title: "Contact us" };

export default function ContactPage() {
  return <ComingSoon title="Contact us">KWELI&apos;s telephone number, email address and hours will be added here before launch.</ComingSoon>;
}
