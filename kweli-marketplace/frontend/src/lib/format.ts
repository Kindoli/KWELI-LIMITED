export type AreaUnit = "acre" | "decimal" | "sqm" | "hectare";

const SQM_PER_UNIT: Record<AreaUnit, number> = {
  acre: 4046.856,
  decimal: 40.46856,
  sqm: 1,
  hectare: 10000,
};

const UNIT_NAMES: Record<AreaUnit, [singular: string, plural: string]> = {
  acre: ["acre", "acres"],
  decimal: ["decimal", "decimals"],
  sqm: ["m²", "m²"],
  hectare: ["hectare", "hectares"],
};

/** "180000000" and "UGX" become "UGX 180,000,000". The amount stays text, so no digits are lost. */
export function formatMoney(amount: string, currency: string): string {
  const [whole = "0", decimals = ""] = amount.split(".");
  const grouped = whole.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  return /[1-9]/.test(decimals) ? `${currency} ${grouped}.${decimals}` : `${currency} ${grouped}`;
}

/** Sizes are stored in square metres and shown in the unit the seller chose. */
export function formatArea(sqm: string, unit: AreaUnit): string {
  const value = Number(sqm);
  const inUnit = Math.round((value / SQM_PER_UNIT[unit]) * 100) / 100;
  const label = `${inUnit.toLocaleString("en-GB")} ${UNIT_NAMES[unit][inUnit === 1 ? 0 : 1]}`;
  return unit === "sqm" ? label : `${label} (${Math.round(value).toLocaleString("en-GB")} m²)`;
}

export const toSqm = (size: number, unit: AreaUnit) => (size * SQM_PER_UNIT[unit]).toFixed(2);

/** "30 December 2026", as people in Kampala would date it */
export function formatDate(moment: string): string {
  return new Date(moment).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "Africa/Kampala" });
}
