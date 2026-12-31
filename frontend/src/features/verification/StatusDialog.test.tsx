import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it } from "vitest";
import { StatusDialog } from "./StatusDialog";
import { statuses } from "./statuses";

it.each(statuses)("$name always shows its limits", async (status) => {
  const user = userEvent.setup();
  render(<StatusDialog status={status} />);
  await user.click(screen.getByRole("button", { name: `What this means: ${status.name}` }));
  expect(screen.getByRole("dialog", { name: status.name })).toBeVisible();
  expect(screen.getByText(status.doesNotMean)).toBeVisible();
  expect(screen.getByText(/not a guarantee of ownership/)).toBeVisible();
});
