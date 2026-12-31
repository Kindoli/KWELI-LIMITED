import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, it, vi } from "vitest";
import { listChips, type Choices } from "./chips";
import { parseFilters, toAddress } from "./filters";
import { SearchFilters } from "./SearchFilters";

const push = vi.fn();
vi.mock("next/navigation", () => ({ useRouter: () => ({ push }) }));
beforeEach(() => push.mockClear());

const choices = {
  reference: {
    categories: [
      { code: "villa", name: "Villa", kind: "home" },
      { code: "farmland", name: "Farmland", kind: "land" },
    ],
    amenities: [{ code: "garden", name: "Garden", applies_to: "home" }],
  },
  places: [{ id: 1, name: "Kira Town", slug: "kira-town", district: "Wakiso", is_popular: true, listing_count: 3 }],
  districts: [
    { id: 1, name: "Wakiso", slug: "wakiso", region: "Central" },
    { id: 2, name: "Gulu", slug: "gulu", region: "Northern" },
  ],
} as unknown as Choices;

function show(raw = {}, base = "/properties", fixed = {}) {
  const filters = parseFilters(raw);
  render(<SearchFilters base={base} filters={filters} fixed={fixed} choices={choices} activeCount={listChips(filters, choices).length} />);
}

it("puts the chosen filters in the address and starts again at page 1", async () => {
  show({ sort: "price_asc", page: "3" });
  await userEvent.selectOptions(screen.getByLabelText("Where?"), "Kira Town");
  await userEvent.type(screen.getByLabelText("Highest price"), "200,000,000");
  await userEvent.click(screen.getByRole("button", { name: "Show properties" }));
  expect(push).toHaveBeenCalledWith("/properties?location=kira-town&price_max=200000000&sort=price_asc");
});

it("asks only what suits the kind of property", () => {
  show({}, "/land", { kind: "land" });
  expect(screen.queryByLabelText("Bedrooms")).toBeNull();
  expect(screen.queryByLabelText("Villa")).toBeNull();
  expect(screen.getByLabelText("Farmland")).toBeInTheDocument();
});

it("shows the current search in the boxes", () => {
  show({ price_min: "50000000", district: "gulu", tenure: "mailo" });
  expect(screen.getByLabelText("Lowest price")).toHaveValue("50,000,000");
  expect(screen.getByLabelText("Where?")).toHaveValue("district/gulu");
  expect(screen.getByLabelText("Mailo")).toBeChecked();
  expect(screen.getByRole("button", { name: "Filters (3)" })).toBeInTheDocument();
});

it("lists each filter with the search that remains without it", () => {
  const chips = listChips(parseFilters({ q: "lake", category: ["villa"], district: "gulu", price_max: "900", page: "2" }), choices);
  expect(chips.map((chip) => [chip.label, toAddress("", chip.without)])).toEqual([
    ["“lake”", "?category=villa&district=gulu&price_max=900"],
    ["Villa", "?q=lake&district=gulu&price_max=900"],
    ["Gulu District", "?q=lake&category=villa&price_max=900"],
    ["Up to UGX 900", "?q=lake&category=villa&district=gulu"],
  ]);
});
