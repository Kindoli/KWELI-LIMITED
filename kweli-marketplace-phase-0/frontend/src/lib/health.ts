export type ApiStatus = "ok" | "not reachable";

/** Ask the API if it is alive. Runs on the server, never in the browser. */
export async function getApiStatus(): Promise<ApiStatus> {
  const base = process.env.API_INTERNAL_URL;
  if (!base) return "not reachable";
  try {
    const response = await fetch(`${base}/api/v1/health`, {
      cache: "no-store",
      signal: AbortSignal.timeout(2000),
    });
    return response.ok ? "ok" : "not reachable";
  } catch {
    return "not reachable";
  }
}
