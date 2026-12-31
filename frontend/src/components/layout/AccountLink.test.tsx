import { render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { AccountLink } from "./AccountLink";

vi.mock("next/navigation", () => ({ usePathname: () => "/" }));
afterEach(() => {
  document.cookie = "kweli_signed_in=; Max-Age=0; Path=/";
});

it("changes from Log in to My account", () => {
  const { unmount } = render(<AccountLink />);
  expect(screen.getByRole("link", { name: "Log in" })).toHaveAttribute("href", "/login");
  unmount();
  document.cookie = "kweli_signed_in=1; Path=/";
  render(<AccountLink />);
  expect(screen.getByRole("link", { name: "My account" })).toHaveAttribute("href", "/account");
});
