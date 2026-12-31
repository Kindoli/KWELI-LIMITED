import { expect, it } from "vitest";
import { formatArea, formatMoney } from "./format";

it.each([
  ["180000000", "UGX", "UGX 180,000,000"],
  ["180000000.00", "UGX", "UGX 180,000,000"],
  ["950", "UGX", "UGX 950"],
  ["1250.50", "USD", "USD 1,250.50"],
  ["9007199254740993", "UGX", "UGX 9,007,199,254,740,993"], // larger than JavaScript numbers can hold
])("formats %s %s", (amount, currency, expected) => {
  expect(formatMoney(amount, currency)).toBe(expected);
});

it.each([
  ["1011.71", "decimal", "25 decimals (1,012 m²)"],
  ["4046.86", "acre", "1 acre (4,047 m²)"],
  ["500", "sqm", "500 m²"],
] as const)("formats %s as %s", (sqm, unit, expected) => {
  expect(formatArea(sqm, unit)).toBe(expected);
});
