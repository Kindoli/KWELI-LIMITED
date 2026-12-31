import { expect, it } from "vitest";
import { answerOf, featuresOf, numberOf, positionOf, textOf } from "./form-values";

function form(values: Record<string, string>) {
  const data = new FormData();
  Object.entries(values).forEach(([name, value]) => data.set(name, value));
  return data;
}

it("turns an empty or missing box into null", () => {
  expect(textOf(form({ title: "  " }), "title")).toBeNull();
  expect(textOf(form({}), "title")).toBeNull();
  expect(textOf(form({ title: " Plot " }), "title")).toBe("Plot");
});

it("accepts commas in numbers and keeps every digit", () => {
  expect(numberOf(form({ price: "9,007,199,254,740,993" }), "price")).toBe("9007199254740993");
  expect(numberOf(form({ price: "," }), "price")).toBeNull();
});

it("knows the difference between no and not answered", () => {
  expect(answerOf(form({ has_title: "no" }), "has_title")).toBe(false);
  expect(answerOf(form({}), "has_title")).toBeNull();
});

it.each([
  ["0.3476, 32.5825", { latitude: "0.3476", longitude: "32.5825" }],
  ["(0.34760012345678, 32.58250098765432)", { latitude: "0.347600", longitude: "32.582500" }],
  ["-0.5 30.2", { latitude: "-0.5", longitude: "30.2" }],
  [null, { latitude: null, longitude: null }],
])("reads the position %s", (text, expected) => expect(positionOf(text)).toEqual(expected));

it.each(["Kampala", "0.3476", "https://maps.app.goo.gl/abc", "0,3476, 32,5825"])("does not guess the position %s", (text) =>
  expect(positionOf(text)).toBe("unclear"),
);

it("reads one feature from each line", () => {
  expect(featuresOf("Road frontage: 30 m\n\n Hours: 8:00 to 17:00 ")).toEqual([
    { label: "Road frontage", value: "30 m" },
    { label: "Hours", value: "8:00 to 17:00" },
  ]);
  expect(featuresOf(null)).toEqual([]);
  expect(featuresOf("Road frontage 30 m")).toBe("unclear");
});
