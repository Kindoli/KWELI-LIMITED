import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it } from "vitest";
import { SearchBar } from "./SearchBar";

it("builds a search using the API's field names", async () => {
  const user = userEvent.setup();
  render(<SearchBar />);
  await user.click(screen.getByLabelText("Homes"));
  await user.type(screen.getByLabelText("Where?"), "Kira");
  await user.selectOptions(screen.getByLabelText("Highest price"), "UGX 200 million");

  const form = screen.getByRole<HTMLFormElement>("search");
  expect(Object.fromEntries(new FormData(form))).toEqual({ kind: "home", q: "Kira", price_max: "200000000" });
  expect(form).toHaveAttribute("action", "/properties");
});
