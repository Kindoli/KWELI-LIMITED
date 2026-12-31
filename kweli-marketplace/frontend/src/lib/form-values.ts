/* Forms give text only. These turn it into what the API expects. An empty box becomes null. */

export function textOf(data: FormData, name: string): string | null {
  const value = data.get(name);
  return typeof value === "string" && value.trim() ? value.trim() : null;
}

/** Keeps the digits as text, and accepts the commas people type: "180,000,000" */
export function numberOf(data: FormData, name: string): string | null {
  return textOf(data, name)?.replace(/[,\s]/g, "") || null;
}

export function answerOf(data: FormData, name: string): boolean | null {
  const value = data.get(name);
  return value === "yes" ? true : value === "no" ? false : null;
}

export const toAnswer = (value: boolean | null) => (value === null ? "" : value ? "yes" : "no");

/** Google Maps copies a position as "0.347600, 32.582500". */
export function positionOf(text: string | null): { latitude: string | null; longitude: string | null } | "unclear" {
  if (!text) return { latitude: null, longitude: null };
  const match = /^\(?\s*(-?\d{1,3}(?:\.\d+)?)\s*[,\s]\s*(-?\d{1,3}(?:\.\d+)?)\s*\)?$/.exec(text);
  const [, latitude, longitude] = match ?? [];
  if (!latitude || !longitude) return "unclear";
  const shorten = (value: string) => value.replace(/(\.\d{6})\d+$/, "$1");
  return { latitude: shorten(latitude), longitude: shorten(longitude) };
}

/** "Frontage: 30 m" on each line becomes a label and a value. */
export function featuresOf(text: string | null): { label: string; value: string }[] | "unclear" {
  const lines = (text ?? "").split("\n").map((line) => line.trim()).filter(Boolean);
  const features = lines.map((line) => {
    const colon = line.indexOf(":");
    return { label: line.slice(0, Math.max(colon, 0)).trim(), value: line.slice(colon + 1).trim() };
  });
  return features.every((feature) => feature.label && feature.value) ? features : "unclear";
}
