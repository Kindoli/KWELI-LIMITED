import { NextResponse, type NextRequest } from "next/server";

/**
 * Sends /api/v1 requests to the private API, so the browser only ever talks to one domain.
 * The address is read when the site runs, not when it is built, so staging and production can share one image.
 */
export function proxy(request: NextRequest) {
  // The readiness check is for our own hosting only
  if (request.nextUrl.pathname.startsWith("/api/v1/health/ready")) return new NextResponse(null, { status: 404 });
  const base = process.env.API_INTERNAL_URL;
  if (!base) return new NextResponse("API address is not configured", { status: 503 });

  // The API limits attempts by address. Our hosting adds the real address at the end of this list.
  // Earlier entries can be typed by anyone, so they are ignored, and so is a header sent by the visitor.
  const headers = new Headers(request.headers);
  headers.set("X-KWELI-Client-IP", request.headers.get("x-forwarded-for")?.split(",").at(-1)?.trim() ?? "");
  return NextResponse.rewrite(new URL(request.nextUrl.pathname + request.nextUrl.search, base), { request: { headers } });
}

export const config = { matcher: "/api/v1/:path*" };
