/** Menu links, kept in one place so the header, phone menu and footer always agree. */
export const mainLinks = [
  { href: "/land", label: "Land" },
  { href: "/homes", label: "Homes" },
  { href: "/how-it-works", label: "How it works" },
  { href: "/verification", label: "Verification" },
] as const;

export const sellLink = { href: "/register?intent=sell", label: "List your property" } as const;
export const loginLink = { href: "/login", label: "Log in" } as const;
export const accountLink = { href: "/account", label: "My account" } as const;

export const footerGroups = [
  {
    title: "Buy",
    links: [
      { href: "/land", label: "Land" },
      { href: "/homes", label: "Homes" },
      { href: "/homes/luxury", label: "Luxury homes" },
    ],
  },
  {
    title: "Sell",
    links: [
      sellLink,
      { href: "/how-it-works#selling", label: "How selling works" },
    ],
  },
  {
    title: "Trust",
    links: [
      { href: "/verification", label: "What our checks mean" },
      { href: "/faq", label: "Questions and answers" },
    ],
  },
  {
    title: "KWELI",
    links: [
      { href: "/about", label: "About" },
      { href: "/contact", label: "Contact" },
      { href: "/privacy", label: "Privacy" },
      { href: "/terms", label: "Terms" },
    ],
  },
] as const;

/** The address of the website, for links that must be complete. Read when the site runs, like the API address. */
export const siteUrl = () => process.env.SITE_URL ?? "http://localhost:3000";
