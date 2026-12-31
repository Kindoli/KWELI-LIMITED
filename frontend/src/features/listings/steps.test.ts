import { expect, it } from "vitest";
import { isEditable, isStep, nextStep, stepOf } from "./steps";

it("goes through the steps and stays on the last", () => {
  expect(nextStep("type")).toBe("facts");
  expect(nextStep("review")).toBe("review");
});

it("finds the step where a missing item belongs", () => {
  expect(stepOf("position")).toBe("location");
  expect(stepOf("title")).toBe("facts");
  expect(stepOf("title_reference")).toBe("ownership");
  expect(stepOf("images")).toBe("photos");
});

it("ignores steps that do not exist", () => expect(isStep("payment")).toBe(false));

it("locks a listing that is in review or closed", () => {
  expect(isEditable("submitted")).toBe(false);
  expect(isEditable("sold")).toBe(false);
  expect(isEditable("published")).toBe(true);
});
