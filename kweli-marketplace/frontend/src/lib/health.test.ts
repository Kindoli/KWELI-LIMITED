import { afterEach, expect, it, vi } from "vitest";
import { getSystemStatus } from "./health";

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

const down = { api: "not reachable", database: "not reachable" };

it("reports ok when the API and database answer", async () => {
  vi.stubEnv("API_INTERNAL_URL", "http://api:8000");
  const fetchMock = vi.fn().mockResolvedValue(new Response('{"status":"ok","database":"ok"}'));
  vi.stubGlobal("fetch", fetchMock);
  expect(await getSystemStatus()).toEqual({ api: "ok", database: "ok" });
  expect(fetchMock.mock.calls[0]?.[0]).toBe("http://api:8000/api/v1/health/ready");
});

it("tells a database problem apart from an API problem", async () => {
  vi.stubEnv("API_INTERNAL_URL", "http://api:8000");
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("{}", { status: 503 })));
  expect(await getSystemStatus()).toEqual({ api: "ok", database: "not reachable" });
});

it("reports a problem instead of crashing when the API is down", async () => {
  vi.stubEnv("API_INTERNAL_URL", "http://api:8000");
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("connection refused")));
  expect(await getSystemStatus()).toEqual(down);
});

it("reports a problem when the address is not set", async () => {
  vi.stubEnv("API_INTERNAL_URL", "");
  expect(await getSystemStatus()).toEqual(down);
});
