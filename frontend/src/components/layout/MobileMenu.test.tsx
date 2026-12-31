import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it, vi } from "vitest";
import { MobileMenu } from "./MobileMenu";

vi.mock("next/navigation", () => ({ usePathname: () => "/land" }));

it("opens, marks the current page, closes with Escape and returns focus", async () => {
  const user = userEvent.setup();
  render(<MobileMenu />);
  const opener = screen.getByRole("button", { name: "Open menu" });
  expect(screen.queryByRole("dialog")).toBeNull();

  await user.click(opener);
  expect(screen.getByRole("dialog", { name: "Menu" })).toBeVisible();
  expect(screen.getByRole("link", { name: "Land" })).toHaveAttribute("aria-current", "page");
  expect(screen.getByRole("link", { name: "Homes" })).not.toHaveAttribute("aria-current");

  await user.keyboard("{Escape}");
  expect(screen.queryByRole("dialog")).toBeNull();
  expect(opener).toHaveFocus();
});
