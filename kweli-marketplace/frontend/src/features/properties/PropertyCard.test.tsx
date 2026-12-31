import { render, screen } from "@testing-library/react";
import { expect, it } from "vitest";
import { PropertyCard } from "./PropertyCard";
import { featuredSamples, latestSamples } from "./samples";

it("shows price, size and place for land, without bedrooms", () => {
  render(<PropertyCard property={featuredSamples[1]!} />);
  expect(screen.getByText("UGX 180,000,000")).toBeInTheDocument();
  expect(screen.getByText("25 decimals (1,012 m²) · Mailo")).toBeInTheDocument();
  expect(screen.queryByText(/bedroom/)).toBeNull();
});

it("labels paid promotion separately from checks", () => {
  const { rerender } = render(<PropertyCard property={featuredSamples[0]!} />);
  expect(screen.getByText("Featured")).toBeInTheDocument();
  rerender(<PropertyCard property={latestSamples[0]!} />);
  expect(screen.queryByText("Featured")).toBeNull();
});

it("links to the page of the listing", () => {
  render(<PropertyCard property={latestSamples[0]!} />);
  expect(screen.getByRole("link", { name: "One acre near the main road" })).toHaveAttribute("href", "/property/sample-4");
});
