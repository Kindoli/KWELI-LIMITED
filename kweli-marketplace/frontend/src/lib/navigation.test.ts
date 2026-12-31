import { expect, it } from "vitest";
import { safeNext } from "./navigation";

it.each(["/account/settings", "/land?tenure=mailo#map"])("allows our own page %s", (path) => {
  expect(safeNext(path)).toBe(path);
});

it.each([
  undefined,
  ["/land", "/homes"],
  "",
  "land",
  "https://evil.example",
  "//evil.example",
  "/\\evil.example",
  "/\t/evil.example",
  "/.//evil.example",
  "javascript:alert(1)",
])("refuses %j", (path) => {
  expect(safeNext(path)).toBe("/account");
});
