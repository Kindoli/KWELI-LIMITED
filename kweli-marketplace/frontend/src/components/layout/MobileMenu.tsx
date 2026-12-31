"use client";

import { Menu } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogDescription, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { mainLinks, sellLink } from "@/lib/site";
import { AccountLink } from "./AccountLink";
import { NavLink } from "./NavLink";

export function MobileMenu() {
  // useState gives a component memory. Here it remembers whether the menu is open.
  const [open, setOpen] = useState(false);
  const close = () => setOpen(false);

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger aria-label="Open menu" className="flex size-11 items-center justify-center rounded text-white lg:hidden">
        <Menu aria-hidden className="size-6" />
      </DialogTrigger>
      <DialogContent side="right">
        <DialogTitle className="text-lg font-semibold text-champagne-300">Menu</DialogTitle>
        <DialogDescription className="sr-only">Pages on this website</DialogDescription>
        <nav aria-label="Phone menu" className="mt-6 flex flex-col gap-2">
          {mainLinks.map((link) => (
            <NavLink key={link.href} href={link.href} onClick={close} className="self-start text-lg">
              {link.label}
            </NavLink>
          ))}
          <AccountLink onClick={close} className="self-start text-lg" />
          <Button asChild className="mt-4">
            <Link href={sellLink.href} onClick={close}>
              {sellLink.label}
            </Link>
          </Button>
        </nav>
      </DialogContent>
    </Dialog>
  );
}
