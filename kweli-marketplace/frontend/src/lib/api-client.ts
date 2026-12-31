import type { components } from "./api-types";

export type User = components["schemas"]["UserOut"];
export type LoginResult = components["schemas"]["LoginResult"];
export type Listing = components["schemas"]["PropertyPrivate"];
export type ListingItem = components["schemas"]["ListingItem"];
export type ListingStatus = Listing["status"];
export type Photo = components["schemas"]["ImageOut"];
export type PrivateDocument = components["schemas"]["DocumentOut"];
export type Reference = components["schemas"]["Reference"];
export type District = components["schemas"]["DistrictItem"];
export type Place = components["schemas"]["LocationItem"];
export type PropertyDetail = components["schemas"]["PropertyDetail"];
export type SearchPage = components["schemas"]["SearchPage"];
export type LocationPage = components["schemas"]["LocationPage"];
export type Sitemap = components["schemas"]["Sitemap"];
export type SellerProfile = components["schemas"]["SellerPrivate"];
export type MfaSetup = components["schemas"]["MfaSetup"];

/** A problem the API explained. `fields` holds one message for each wrong field. */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
    readonly fields: Record<string, string> = {},
  ) {
    super(message);
  }
}

/** The single place where the browser calls the API. The extra header shows that the request came from our own pages. */
export async function send<T = null>(method: "POST" | "PATCH" | "DELETE", path: string, body?: object): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`/api/v1${path}`, {
      method,
      headers: { "Content-Type": "application/json", "X-KWELI-Request": "1" },
      body: body && JSON.stringify(body),
    });
  } catch {
    throw new ApiError(0, "offline", "We could not reach KWELI. Check your connection and try again.");
  }
  const answer = await response.json().catch(() => null);
  if (response.ok) return answer as T;
  const error = answer?.error;
  throw new ApiError(
    response.status,
    error?.code ?? "unknown",
    error?.message ?? "Something went wrong. Please try again in a few minutes.",
    error?.fields,
  );
}
