"use client";

import { useSyncExternalStore, type ComponentProps } from "react";
import { accountLink, loginLink } from "@/lib/site";
import { NavLink } from "./NavLink";

const isSignedIn = () => document.cookie.split("; ").includes("kweli_signed_in=1");

/**
 * "Log in" or "My account". The cookie it reads is only a hint for this label and opens nothing.
 * The real session cookie cannot be read by scripts.
 */
export function AccountLink(props: Omit<ComponentProps<typeof NavLink>, "href">) {
  // On the server the answer is always "no", so pages stay ready-made and fast. The browser corrects it.
  const signedIn = useSyncExternalStore(() => () => {}, isSignedIn, () => false);
  const link = signedIn ? accountLink : loginLink;
  return (
    <NavLink href={link.href} {...props}>
      {link.label}
    </NavLink>
  );
}
