import { act, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import type { Listing } from "@/lib/api-client";
import { axe } from "@/test/axe";
import { LocationStep } from "./LocationStep";
import { OwnershipStep } from "./OwnershipStep";
import { PhotosStep } from "./PhotosStep";
import { PriceStep } from "./PriceStep";
import { ReviewStep } from "./ReviewStep";
import { StatusPanel } from "./StatusPanel";

const router = { push: vi.fn(), refresh: vi.fn() };
vi.mock("next/navigation", () => ({ useRouter: () => router }));

const api = vi.fn<typeof fetch>();
beforeEach(() => vi.stubGlobal("fetch", api));
afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetAllMocks();
});

const answers = (status: number, body: unknown) => api.mockResolvedValueOnce(new Response(JSON.stringify(body), { status }));
const refuses = (status: number, code: string, message: string, fields = {}) => answers(status, { error: { code, message, fields } });
const sent = () => JSON.parse(String(api.mock.lastCall?.[1]?.body));
const click = (name: string | RegExp) => userEvent.click(screen.getByRole("button", { name }));

function photo(id: string, is_cover = false): Listing["images"][number] {
  return { id, url_400: "/4", url_800: "/8", url_1600: "/16", alt_text: null, width: 1600, height: 1000, sort_order: 0, is_cover };
}

function listing(changes: Partial<Listing> = {}): Listing {
  return {
    id: "1",
    reference: "KW-P-000001",
    slug: null,
    seller_id: "2",
    status: "draft",
    kind: "land",
    category_code: "residential_land",
    title: "Plot in Kira",
    description: null,
    price: "180000000.00",
    currency: "UGX",
    is_negotiable: false,
    tenure: null,
    lease_years_remaining: null,
    land_size: null,
    land_size_unit: null,
    bedrooms: null,
    bathrooms: null,
    floor_area_sqm: null,
    year_built: null,
    condition: null,
    has_title: null,
    title_reference: null,
    no_title_reason: null,
    has_encumbrances: null,
    encumbrance_details: null,
    has_occupants: null,
    occupant_details: null,
    location: null,
    amenities: [],
    features: [],
    images: [],
    documents: [],
    badges: { seller_verified: false, documents_reviewed: false, independently_inspected: false, kweli_verified: false },
    missing_items: [],
    staff_hold: false,
    expires_at: null,
    updated_at: "2026-12-30T10:00:00Z",
    status_history: [],
    ...changes,
  };
}

it("saves a step of a draft and opens the next one", async () => {
  answers(200, listing());
  render(<PriceStep listing={listing()} />);
  const price = screen.getByLabelText("Price");
  expect(price).toHaveValue("180,000,000");
  await userEvent.clear(price);
  await userEvent.type(price, "175,500,000");
  await click("Save and continue");
  expect(sent()).toEqual({ price: "175500000", currency: "UGX", is_negotiable: false, confirm_material_change: false });
  expect(router.push).toHaveBeenCalledWith("/seller/listings/1?step=photos");
});

it("asks before a change takes a published listing back to review", async () => {
  refuses(409, "material_change_confirmation_required", "You changed an important fact (price).");
  answers(200, listing({ status: "submitted" }));
  render(<PriceStep listing={listing({ status: "published" })} />);
  await click("Save");
  expect(await screen.findByRole("alert")).toHaveTextContent("You changed an important fact");
  await click("Save and send for review");
  expect(sent().confirm_material_change).toBe(true);
  await waitFor(() => expect(router.refresh).toHaveBeenCalled());
});

it("explains a gap that belongs to another step", async () => {
  refuses(422, "listing_incomplete", "Some things are still missing.", { title_reference: "Give the title reference." });
  render(<PriceStep listing={listing({ status: "published" })} />);
  await click("Save");
  expect(await screen.findByRole("alert")).toHaveTextContent("Complete the other steps first. Give the title reference.");
});

it("asks for a district first, then offers only its places", async () => {
  const { container } = render(
    <LocationStep
      listing={listing()}
      districts={[
        { name: "Wakiso", slug: "wakiso" },
        { name: "Mukono", slug: "mukono" },
      ]}
      places={[{ id: 1, name: "Kira Town", slug: "kira-town", district: "Wakiso", is_popular: true, listing_count: 0 }]}
    />,
  );
  await click("Save and continue");
  expect(await screen.findByText("Choose a district.")).toBeVisible();
  expect(screen.getByLabelText("District")).toHaveFocus();
  expect(api).not.toHaveBeenCalled();

  await userEvent.selectOptions(screen.getByLabelText("District"), "mukono");
  expect(screen.queryByLabelText("Place")).toBeNull();
  await userEvent.selectOptions(screen.getByLabelText("District"), "wakiso");
  await userEvent.selectOptions(screen.getByLabelText("Place"), "kira-town");
  await userEvent.type(screen.getByLabelText("Map position"), "0.3976, 32.6393");
  answers(200, listing());
  await click("Save and continue");
  expect(sent().location).toEqual({
    district: "wakiso",
    place: "kira-town",
    address: null,
    latitude: "0.3976",
    longitude: "32.6393",
    show_exact: false,
  });
  expect((await axe(container)).violations).toEqual([]);
});

it("asks only the ownership questions that apply", async () => {
  const { container } = render(<OwnershipStep listing={listing()} />);
  expect(screen.queryByLabelText("Title reference")).toBeNull();
  const title = screen.getByRole("group", { name: "Is there a certificate of title?" });
  await userEvent.click(title.querySelector("input[value=yes]")!);
  expect(screen.getByLabelText("Title reference")).toBeVisible();
  await userEvent.click(title.querySelector("input[value=no]")!);
  expect(screen.queryByLabelText("Title reference")).toBeNull();
  expect(screen.getByLabelText("Why is there no certificate?")).toBeVisible();
  await userEvent.selectOptions(screen.getByLabelText("How is the land held?"), "leasehold");
  expect(screen.getByLabelText("Years left on the lease")).toBeVisible();
  expect((await axe(container)).violations).toEqual([]);
});

it("moves photographs and changes the cover", async () => {
  const { container } = render(<PhotosStep listing={listing({ images: [photo("a", true), photo("b")] })} limits={{ min_images: 5, max_images: 30 }} />);
  answers(200, []);
  await click("Move photograph 2 earlier");
  expect(sent().images.map((image: { id: string }) => image.id)).toEqual(["b", "a"]);
  answers(200, []);
  await click("Make cover: photograph 2");
  expect(sent().images.map((image: { is_cover: boolean }) => image.is_cover)).toEqual([false, true]);
  expect((await axe(container)).violations).toEqual([]);
});

it("sends a photograph to storage, and lets a failed one be tried again", async () => {
  const requests: FakeRequest[] = [];
  class FakeRequest {
    upload = {} as XMLHttpRequestUpload;
    status = 0;
    headers: Record<string, string> = {};
    onload?: () => void;
    onerror?: () => void;
    open = vi.fn();
    send = vi.fn(() => void requests.push(this));
    setRequestHeader = (name: string, value: string) => void (this.headers[name] = value);
  }
  vi.stubGlobal("XMLHttpRequest", FakeRequest);
  answers(201, { upload_key: "key-1", upload_url: "http://storage/1" });
  render(<PhotosStep listing={listing()} limits={{ min_images: 5, max_images: 30 }} />);
  await userEvent.upload(screen.getByLabelText("Add photographs"), new File(["x"], "front.jpg", { type: "image/jpeg" }));
  await waitFor(() => expect(requests).toHaveLength(1));
  expect(requests[0]?.headers).toEqual({ "x-ms-blob-type": "BlockBlob" });
  act(() => requests[0]?.onerror?.());
  expect(await screen.findByRole("alert")).toHaveTextContent("The upload stopped.");

  answers(201, { upload_key: "key-2", upload_url: "http://storage/2" });
  answers(201, photo("a"));
  await click("Try again: front.jpg");
  await waitFor(() => expect(requests).toHaveLength(2));
  await act(async () => {
    requests[1]!.status = 201;
    requests[1]!.onload?.();
  });
  await waitFor(() => expect(router.refresh).toHaveBeenCalled());
  expect(sent()).toEqual({ upload_key: "key-2" });
  expect(screen.queryByRole("list", { name: "Uploads" })).toBeNull();
});

it("shows what is missing instead of the send button", () => {
  render(<ReviewStep listing={listing({ missing_items: [{ code: "position", message: "Add the map position." }] })} />);
  expect(screen.getByRole("link", { name: "Add the map position." })).toHaveAttribute("href", "/seller/listings/1?step=location");
  expect(screen.queryByRole("button", { name: "Send for review" })).toBeNull();
});

it("needs the declaration before it sends a listing", async () => {
  render(<ReviewStep listing={listing()} />);
  await click("Send for review");
  expect(await screen.findByText("Please confirm this before you send the listing.")).toBeVisible();
  expect(api).not.toHaveBeenCalled();
  answers(200, listing({ status: "submitted" }));
  await userEvent.click(screen.getByRole("checkbox"));
  await click("Send for review");
  expect(sent()).toEqual({ declaration_accepted: true });
});

it("asks why a listing is withdrawn", async () => {
  render(<StatusPanel listing={listing({ status: "published", slug: "plot-1" })} />);
  await click("Withdraw");
  await userEvent.type(screen.getByLabelText("Why?"), "Sold to family");
  answers(200, listing({ status: "withdrawn" }));
  await click("Withdraw listing");
  expect(sent()).toEqual({ status: "withdrawn", reason: "Sold to family" });
  await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
});

it("offers no way to publish while KWELI holds the listing", () => {
  render(<StatusPanel listing={listing({ status: "paused", staff_hold: true })} />);
  expect(screen.getByText(/KWELI paused this listing/)).toBeVisible();
  expect(screen.queryByRole("button", { name: "Publish again" })).toBeNull();
});
