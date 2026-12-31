import { existsSync } from "node:fs";
import { expect, it } from "vitest";
import { footerGroups, loginLink, mainLinks, sellLink } from "./site";

it("has a page behind every menu link", () => {
  const links = [...mainLinks, sellLink, loginLink, ...footerGroups.flatMap((group) => [...group.links])];
  for (const { href } of links) {
    expect(existsSync(`src/app/(public)${href.split(/[?#]/)[0]}/page.tsx`), href).toBe(true);
  }
});
