// @vitest-environment node
import { NextRequest } from "next/server";
import { afterEach, expect, it, vi } from "vitest";
import { proxy } from "./proxy";

afterEach(() => vi.unstubAllEnvs());

it("forwards API requests, but keeps the readiness check private", () => {
  vi.stubEnv("API_INTERNAL_URL", "http://api:8000");
  const forwarded = proxy(new NextRequest("http://localhost:3000/api/v1/locations?popular=true"));
  expect(forwarded.headers.get("x-middleware-rewrite")).toBe("http://api:8000/api/v1/locations?popular=true");
  expect(proxy(new NextRequest("http://localhost:3000/api/v1/health/ready")).status).toBe(404);
});

it("reports only the address that our hosting saw", () => {
  vi.stubEnv("API_INTERNAL_URL", "http://api:8000");
  const request = new NextRequest("http://localhost:3000/api/v1/auth/login", {
    headers: { "X-Forwarded-For": "1.1.1.1, 192.0.2.9", "X-KWELI-Client-IP": "2.2.2.2" },
  });
  expect(proxy(request).headers.get("x-middleware-request-x-kweli-client-ip")).toBe("192.0.2.9");
});
