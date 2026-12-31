"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ComponentProps } from "react";
import { cn } from "@/lib/cn";

/** A menu link that marks the page you are on, both visibly and for screen readers. */
export function NavLink({ href, className, ...props }: Omit<ComponentProps<typeof Link>, "href"> & { href: string }) {
  const pathname = usePathname();
  const isCurrent = pathname === href || pathname.startsWith(`${href}/`);
  return (
    <Link
      href={href}
      aria-current={isCurrent ? "page" : undefined}
      className={cn(
        "inline-flex min-h-11 items-center border-b-2 border-transparent text-white hover:text-champagne-300 aria-[current=page]:border-gold-500 aria-[current=page]:text-champagne-300",
        className,
      )}
      {...props}
    />
  );
}
