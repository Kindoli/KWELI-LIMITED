type Answer = "ok" | "not reachable";
export type SystemStatus = { api: Answer; database: Answer };

/** Ask the API if it is alive and can reach its database. Runs on the server, never in the browser. */
export async function getSystemStatus(): Promise<SystemStatus> {
  const base = process.env.API_INTERNAL_URL;
  if (!base) return { api: "not reachable", database: "not reachable" };
  try {
    const response = await fetch(`${base}/api/v1/health/ready`, {
      cache: "no-store",
      signal: AbortSignal.timeout(8000), // the API itself waits up to 5 seconds for the database
    });
    // Any answer means the API is alive. Only a good answer means the database is too.
    return { api: "ok", database: response.ok ? "ok" : "not reachable" };
  } catch {
    return { api: "not reachable", database: "not reachable" };
  }
}
