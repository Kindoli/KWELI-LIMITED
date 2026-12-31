import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

/** Join CSS classes. When two conflict, the later one wins. */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}
