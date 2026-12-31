import { expect, it } from "vitest";
import { hasFilters, parseFilters, toAddress, toApiQuery } from "./filters";

const roundTrip = (address: string) => {
  const raw: Record<string, string[]> = {};
  new URLSearchParams(address).forEach((value, name) => (raw[name] ??= []).push(value));
  return parseFilters(raw);
};

it("gives an empty search a clean address", () => {
  const filters = parseFilters({ q: "", price_min: "", price_max: "", currency: "UGX", land_unit: "acre", page: "1" });
  expect(toAddress("/land", filters)).toBe("/land");
  expect(hasFilters(filters)).toBe(false);
});

it("keeps every filter in the address", () => {
  const address =
    "q=lake+view&kind=home&category=villa&category=house&district=wakiso&location=kira-town&price_min=5&price_max=200000000&currency=USD" +
    "&land_min=10&land_max=50&land_unit=acre&bedrooms_min=3&bathrooms_min=2&tenure=mailo&tenure=freehold&status=documents_reviewed" +
    "&amenities=garden&is_luxury=true&sort=price_asc&page=3";
  expect(toAddress("/properties", roundTrip(address))).toBe(`/properties?${address}`);
});

it("leaves out what makes no sense", () => {
  const filters = parseFilters({
    q: "a",
    kind: "car",
    category: ["../x", "villa"],
    price_max: "cheap",
    bedrooms_min: "0",
    tenure: "forever",
    sort: "relevance",
    page: "-4",
    is_luxury: "maybe",
  });
  expect(toAddress("", filters)).toBe("?category=villa");
});

it("accepts commas, and a range in the wrong order", () => {
  const filters = parseFilters({ price_min: "200,000,000", price_max: "50 000 000" });
  expect([filters.price_min, filters.price_max]).toEqual(["50000000", "200000000"]);
});

it("reads the one box for districts and places", () => {
  expect(parseFilters({ place: "district/wakiso" }).district).toEqual(["wakiso"]);
  expect(parseFilters({ place: "kira-town" }).location).toEqual(["kira-town"]);
  expect(toAddress("", parseFilters({ place: "" }))).toBe("");
});

it("gives the API square metres", () => {
  const query = toApiQuery(parseFilters({ land_min: "1", land_max: "2.5", land_unit: "acre" }));
  expect(query.toString()).toBe("currency=UGX&page=1&land_min_sqm=4046.86&land_max_sqm=10117.14");
});
