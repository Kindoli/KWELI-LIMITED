import type { Metadata } from "next";
import { LegalDraft } from "@/components/layout/LegalDraft";

export const metadata: Metadata = { title: "Terms" };

export default function TermsPage() {
  return (
    <LegalDraft
      title="Terms"
      topics={[
        "What KWELI does, and what it does not do",
        "What each verification status means and its limits",
        "Rules for sellers and their listings",
        "Commission and featured listings",
        "How reports and complaints are handled",
        "Which law applies",
      ]}
    />
  );
}
