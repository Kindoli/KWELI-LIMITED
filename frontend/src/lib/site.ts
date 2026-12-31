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

/** Matches the popular places in the database seed. Phase 5 reads them from the API. */
export const popularPlaces = [
  { slug: "kololo", name: "Kololo" },
  { slug: "nakasero", name: "Nakasero" },
  { slug: "naguru", name: "Naguru" },
  { slug: "bugolobi", name: "Bugolobi" },
  { slug: "muyenga", name: "Muyenga" },
  { slug: "ntinda", name: "Ntinda" },
  { slug: "munyonyo", name: "Munyonyo" },
  { slug: "entebbe-town", name: "Entebbe Town" },
  { slug: "kira-town", name: "Kira Town" },
  { slug: "najjera", name: "Najjera" },
  { slug: "namugongo", name: "Namugongo" },
  { slug: "lubowa", name: "Lubowa" },
  { slug: "mukono-town", name: "Mukono Town" },
] as const;
