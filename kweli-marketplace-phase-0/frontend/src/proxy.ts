import { NextResponse, type NextRequest } from "next/server";

/**
 * Sends /api/v1 requests to the private API, so the browser only ever talks to one domain.
 * The address is read when the site runs, not when it is built, so staging and production can share one image.
 */
export function proxy(request: NextRequest) {
  const base = process.env.API_INTERNAL_URL;
  if (!base) return new NextResponse("API address is not configured", { status: 503 });
  return NextResponse.rewrite(new URL(request.nextUrl.pathname + request.nextUrl.search, base));
}

export const config = { matcher: "/api/v1/:path*" };
