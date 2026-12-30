import { afterEach, expect, it, vi } from "vitest";
import { getApiStatus } from "./health";

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

it("reports ok when the API answers", async () => {
  vi.stubEnv("API_INTERNAL_URL", "http://api:8000");
  const fetchMock = vi.fn().mockResolvedValue(new Response('{"status":"ok"}'));
  vi.stubGlobal("fetch", fetchMock);
  expect(await getApiStatus()).toBe("ok");
  expect(fetchMock.mock.calls[0]?.[0]).toBe("http://api:8000/api/v1/health");
});

it("reports a problem instead of crashing when the API is down", async () => {
  vi.stubEnv("API_INTERNAL_URL", "http://api:8000");
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("connection refused")));
  expect(await getApiStatus()).toBe("not reachable");
});

it("reports a problem when the address is not set", async () => {
  vi.stubEnv("API_INTERNAL_URL", "");
  expect(await getApiStatus()).toBe("not reachable");
});
