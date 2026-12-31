import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { axe } from "@/test/axe";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { goTo } from "@/lib/navigation";
import { LoginForm } from "./LoginForm";
import { MfaForm } from "./MfaForm";
import { ForgotPasswordForm, ResetPasswordForm } from "./PasswordResetForms";
import { RegisterForm } from "./RegisterForm";

vi.mock("@/lib/navigation", async (original) => ({ ...(await original<object>()), goTo: vi.fn() }));

const api = vi.fn<typeof fetch>();
beforeEach(() => vi.stubGlobal("fetch", api));
afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetAllMocks();
  window.location.hash = "";
});

const answers = (status: number, body?: unknown) =>
  api.mockResolvedValueOnce(new Response(body === undefined ? null : JSON.stringify(body), { status }));
const refuses = (status: number, code: string, message: string, fields = {}) =>
  answers(status, { error: { code, message, fields, request_id: "1" } });
const sent = () => JSON.parse(String(api.mock.lastCall?.[1]?.body));

async function fillLogin() {
  await userEvent.type(screen.getByLabelText("Email"), "amina@example.com");
  await userEvent.type(screen.getByLabelText("Password"), "seven quiet herons");
  await userEvent.click(screen.getByRole("button", { name: "Log in" }));
}

it("logs in and opens the page that was asked for", async () => {
  answers(200, { user: { mfa_enabled: false }, mfa_required: false });
  render(<LoginForm next="/account/settings" />);
  await fillLogin();
  expect(sent()).toEqual({ email: "amina@example.com", password: "seven quiet herons" });
  expect(api.mock.lastCall?.[1]?.headers).toMatchObject({ "X-KWELI-Request": "1" });
  expect(goTo).toHaveBeenCalledWith("/account/settings");
});

it("asks staff for a code, or to set one up", async () => {
  answers(200, { user: { mfa_enabled: false }, mfa_required: true });
  render(<LoginForm next="/account" />);
  await fillLogin();
  expect(goTo).toHaveBeenCalledWith("/mfa?setup=1&next=%2Faccount");
});

it("explains a failed login and moves the keyboard to the message", async () => {
  refuses(401, "invalid_credentials", "Email or password is not correct.");
  render(<LoginForm next="/account" />);
  await fillLogin();
  const message = await screen.findByRole("alert");
  expect(message).toHaveTextContent("Email or password is not correct.");
  expect(message).toHaveFocus();
  expect(screen.getByLabelText("Email")).toHaveValue("amina@example.com");
});

it("explains a lost connection", async () => {
  api.mockRejectedValueOnce(new TypeError("Failed to fetch"));
  render(<LoginForm next="/account" />);
  await fillLogin();
  expect(await screen.findByRole("alert")).toHaveTextContent("Check your connection");
});

const register = <RegisterForm countries={[{ code: "UG", name: "Uganda" }]} termsVersion="t1" privacyVersion="p1" />;

it("needs the terms and privacy notice, and never assumes marketing", async () => {
  render(register);
  for (const box of screen.getAllByRole("checkbox")) expect(box).not.toBeChecked();
  await userEvent.click(screen.getByRole("button", { name: "Create account" }));
  expect(screen.getByRole("checkbox", { name: /accept the terms/ })).toHaveFocus();
  expect(screen.getByText("Please accept the terms to create an account.")).toBeVisible();
  expect(api).not.toHaveBeenCalled();
});

it("shows a problem beside its field, then says to check the email", async () => {
  const { container } = render(register);
  await userEvent.type(screen.getByLabelText("Full name"), "Amina K");
  await userEvent.type(screen.getByLabelText("Email"), "amina@example.com");
  await userEvent.type(screen.getByLabelText("Password"), "short");
  await userEvent.click(screen.getByRole("checkbox", { name: /accept the terms/ }));
  await userEvent.click(screen.getByRole("checkbox", { name: /privacy notice/ }));

  refuses(422, "validation_error", "Please check the form.", { password: "Use 12 characters or more." });
  await userEvent.click(screen.getByRole("button", { name: "Create account" }));
  const password = screen.getByLabelText("Password");
  await waitFor(() => expect(password).toHaveFocus());
  expect(password).toHaveAccessibleDescription(/Use 12 characters or more\./);
  expect(password).toHaveValue("short"); // nothing typed is lost
  expect((await axe(container)).violations).toEqual([]);

  answers(202, null);
  await userEvent.click(screen.getByRole("button", { name: "Create account" }));
  expect(await screen.findByRole("heading", { name: "Check your email" })).toHaveFocus();
  expect(sent()).toMatchObject({ accept_terms_version: "t1", accept_privacy_version: "p1", marketing: false, country_code: null });
});

it("sends a reset link without saying whether the account exists", async () => {
  answers(202, null);
  render(<ForgotPasswordForm />);
  await userEvent.type(screen.getByLabelText("Email"), "nobody@example.com");
  await userEvent.click(screen.getByRole("button", { name: "Send me a link" }));
  expect(await screen.findByText(/If this email has an account/)).toBeVisible();
});

it("uses the secret after # and then removes it from the address", async () => {
  window.location.hash = "#token=secret-from-the-email";
  answers(204);
  render(<ResetPasswordForm />);
  await userEvent.type(screen.getByLabelText("New password"), "eleven loud kettles");
  await userEvent.click(screen.getByRole("button", { name: "Save new password" }));
  expect(await screen.findByRole("link", { name: "Log in" })).toBeVisible();
  expect(sent()).toEqual({ token: "secret-from-the-email", new_password: "eleven loud kettles" });
  expect(window.location.hash).toBe("");
});

it("offers a new link when the old one does not work", async () => {
  refuses(422, "validation_error", "Please check the form.", { token: "Too short" });
  render(<ResetPasswordForm />);
  await userEvent.click(screen.getByRole("button", { name: "Save new password" }));
  expect(await screen.findByRole("link", { name: "Ask for a new password" })).toHaveAttribute("href", "/forgot-password");
});

it("shows the key for two-step login only after asking for it", async () => {
  render(<MfaForm next="/account" needsSetup />);
  expect(screen.queryByLabelText("6-digit code")).toBeNull();
  answers(200, { secret: "ABCDEFGH", otpauth_uri: "otpauth://totp/KWELI:a?secret=ABCDEFGH" });
  await userEvent.click(screen.getByRole("button", { name: "Start set-up" }));
  expect(await screen.findByText("ABCD EFGH")).toBeVisible();
  answers(200, { mfa_passed: true });
  await userEvent.type(screen.getByLabelText("6-digit code"), "123 456");
  await userEvent.click(screen.getByRole("button", { name: "Continue" }));
  expect(sent()).toEqual({ code: "123456" });
  expect(goTo).toHaveBeenCalledWith("/account");
});

it("sends the choice to buy or sell", async () => {
  render(<RegisterForm countries={[]} termsVersion="t1" privacyVersion="p1" wantsToSell />);
  expect(screen.getByRole("radio", { name: /^Sell/ })).toBeChecked();
  await userEvent.click(screen.getByRole("checkbox", { name: /accept the terms/ }));
  await userEvent.click(screen.getByRole("checkbox", { name: /privacy notice/ }));
  answers(202, null);
  await userEvent.click(screen.getByRole("button", { name: "Create account" }));
  expect(sent().wants_to_sell).toBe(true);
});

it.each([
  [true, "/seller"],
  [false, "/account"],
])("opens the right page after login when wants_to_sell is %s", async (wants_to_sell, page) => {
  answers(200, { user: { mfa_enabled: false, wants_to_sell }, mfa_required: false });
  render(<LoginForm />);
  await fillLogin();
  expect(goTo).toHaveBeenCalledWith(page);
});
