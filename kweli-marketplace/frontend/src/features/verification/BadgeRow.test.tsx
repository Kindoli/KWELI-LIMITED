import { render, screen } from "@testing-library/react";
import { expect, it } from "vitest";
import { BadgeRow } from "./BadgeRow";

const none = {
  seller_verified: false,
  documents_reviewed: false,
  independently_inspected: false,
  kweli_verified: false,
};

it("never implies a property check from a seller check", () => {
  const { container } = render(<BadgeRow badges={{ ...none, seller_verified: true }} />);
  expect(container).toBeEmptyDOMElement();
});

it("shows a document review on its own", () => {
  render(<BadgeRow badges={{ ...none, documents_reviewed: true }} />);
  expect(screen.getByText("Documents Reviewed")).toBeInTheDocument();
  expect(screen.queryByText("KWELI Verified")).toBeNull();
});

it("shows one badge when a property is KWELI Verified", () => {
  render(
    <BadgeRow
      badges={{ seller_verified: true, documents_reviewed: true, independently_inspected: true, kweli_verified: true }}
    />,
  );
  expect(screen.getAllByRole("listitem")).toHaveLength(1);
  expect(screen.getByText("KWELI Verified")).toBeInTheDocument();
});
