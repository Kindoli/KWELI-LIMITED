export type Badges = {
  seller_verified: boolean;
  documents_reviewed: boolean;
  independently_inspected: boolean;
  kweli_verified: boolean;
};

export type StatusCode = keyof Badges;

type Status = { code: StatusCode; name: string; short: string; means: string; doesNotMean: string; valid: string };

/** The agreed definitions, from section 4 of the product requirements. Change them there first. */
export const statuses: readonly Status[] = [
  {
    code: "seller_verified",
    name: "Seller Verified",
    short: "The person or business selling was identified.",
    means:
      "KWELI compared identity or business documents with the person or company, and confirmed their email and telephone.",
    doesNotMean: "That the seller owns the property, or is honest.",
    valid: "12 months",
  },
  {
    code: "documents_reviewed",
    name: "Documents Reviewed",
    short: "The papers were compared with a dated registry search.",
    means:
      "A reviewer or legal partner compared the seller's documents with a dated registry search and recorded what they found.",
    doesNotMean: "That ownership is guaranteed, or that nothing has changed since the search.",
    valid: "90 days",
  },
  {
    code: "independently_inspected",
    name: "Independently Inspected",
    short: "A named person visited the property.",
    means: "A named person visited, confirmed the location and visible condition, and recorded evidence.",
    doesNotMean:
      "That boundaries are certified, unless a registered surveyor did so, or that a building is structurally sound.",
    valid: "180 days",
  },
  {
    code: "kweli_verified",
    name: "KWELI Verified",
    short: "All three checks are current, and a second person approved.",
    means: "All three checks are current, no serious concern is unresolved, and a second person approved the result.",
    doesNotMean: "A guarantee, insurance or legal advice.",
    valid: "Until the first of the three checks expires",
  },
];

export const LIMITATION_TEXT =
  "This records checks made on the dates shown. It is not a guarantee of ownership or legal advice. Use your own advocate and surveyor before paying.";
