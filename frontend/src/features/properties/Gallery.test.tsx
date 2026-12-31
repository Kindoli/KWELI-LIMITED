import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it } from "vitest";
import { axe } from "@/test/axe";
import { Gallery } from "./Gallery";

const image = (id: string, alt_text: string | null, is_cover = false) => ({
  id,
  alt_text,
  is_cover,
  url_400: `/${id}-400.webp`,
  url_800: `/${id}-800.webp`,
  url_1600: `/${id}-1600.webp`,
  width: 1600,
  height: 1000,
  sort_order: 0,
});

it("opens on the cover and goes round in both directions", async () => {
  const { container } = render(<Gallery title="Plot in Kira" images={[image("a", "The road"), image("b", null, true)]} />);
  expect(screen.getByRole("img", { name: "Plot in Kira, photograph 2" })).toHaveAttribute("src", "/b-800.webp");
  await userEvent.click(screen.getByRole("button", { name: "Next photograph" }));
  expect(screen.getByRole("img", { name: "The road" })).toBeVisible();
  await userEvent.click(screen.getByRole("button", { name: "Previous photograph" }));
  expect(screen.getByRole("button", { name: "Show photograph 2" })).toHaveAttribute("aria-current", "true");
  expect((await axe(container)).violations).toEqual([]);
});
