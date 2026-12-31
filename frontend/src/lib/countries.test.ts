import { expect, it } from "vitest";
import { listCountries } from "./countries";

it("lists every country once, with a name, and Uganda first", () => {
  const countries = listCountries();
  expect(countries[0]).toEqual({ code: "UG", name: "Uganda" });
  expect(countries).toHaveLength(249);
  expect(new Set(countries.map((country) => country.code)).size).toBe(249);
  expect(countries.filter((country) => country.name === country.code)).toEqual([]);
});
