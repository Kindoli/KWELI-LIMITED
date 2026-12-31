import Link from "next/link";
import { Wordmark } from "@/components/brand/Logo";
import { footerGroups } from "@/lib/site";

export function Footer() {
  return (
    <footer className="on-dark bg-green-950 text-white">
      <div className="mx-auto grid max-w-7xl gap-10 px-4 py-14 md:px-8 lg:grid-cols-[1.4fr_3fr]">
        <div>
          <Wordmark className="h-7" />
          <p className="mt-4 font-display text-2xl italic text-champagne-300">Without Fear.</p>
          <p className="mt-4 max-w-xs text-sm leading-relaxed text-white/80">
            A check is a record of what was seen on a date. It is not a guarantee of ownership or legal advice.
          </p>
        </div>
        <div className="grid grid-cols-2 gap-8 md:grid-cols-4">
          {footerGroups.map((group) => (
            <nav key={group.title} aria-label={group.title}>
              <h2 className="text-sm font-semibold text-champagne-300">{group.title}</h2>
              <ul className="mt-2 text-sm">
                {group.links.map((link) => (
                  <li key={link.href}>
                    <Link href={link.href} className="inline-flex min-h-11 items-center text-white/90 hover:text-champagne-300">
                      {link.label}
                    </Link>
                  </li>
                ))}
              </ul>
            </nav>
          ))}
        </div>
      </div>
    </footer>
  );
}
