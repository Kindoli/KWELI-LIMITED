import type { Metadata } from "next";
import { LegalDraft } from "@/components/layout/LegalDraft";

export const metadata: Metadata = { title: "Privacy" };

export default function PrivacyPage() {
  return (
    <LegalDraft
      title="Privacy"
      topics={[
        "What information KWELI collects, and why",
        "Who can see identity and property documents",
        "Where information is stored, including outside Uganda",
        "How long it is kept",
        "How to see, correct or delete your information",
        "Cookies and website statistics",
      ]}
    />
  );
}
