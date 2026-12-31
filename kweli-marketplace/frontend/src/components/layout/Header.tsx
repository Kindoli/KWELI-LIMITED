import { Search } from "lucide-react";
import Link from "next/link";
import { Wordmark } from "@/components/brand/Logo";
import { Button } from "@/components/ui/button";
import { mainLinks, sellLink } from "@/lib/site";
import { AccountLink } from "./AccountLink";
import { MobileMenu } from "./MobileMenu";
import { NavLink } from "./NavLink";

export function Header() {
  return (
    <header className="on-dark bg-green-950">
      <div className="mx-auto flex h-18 max-w-7xl items-center gap-8 px-4 md:px-8">
        <Link href="/" aria-label="KWELI home" className="flex min-h-11 items-center">
          <Wordmark />
        </Link>
        <nav aria-label="Main menu" className="hidden gap-7 text-sm lg:flex">
          {mainLinks.map((link) => (
            <NavLink key={link.href} href={link.href}>
              {link.label}
            </NavLink>
          ))}
        </nav>
        <div className="ml-auto flex items-center gap-2 lg:gap-6">
          <AccountLink className="hidden text-sm lg:inline-flex" />
          <Button asChild className="hidden lg:inline-flex">
            <Link href={sellLink.href}>{sellLink.label}</Link>
          </Button>
          <Link href="/properties" aria-label="Search properties" className="flex size-11 items-center justify-center rounded text-white lg:hidden">
            <Search aria-hidden className="size-5" />
          </Link>
          <MobileMenu />
        </div>
      </div>
    </header>
  );
}
