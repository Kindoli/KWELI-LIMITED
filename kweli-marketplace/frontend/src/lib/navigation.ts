/** Where to go after login. Only pages on this website are allowed, or a link could send people to a false one. */
export function safeNext(next: string | string[] | undefined): string {
  const home = "/account";
  if (typeof next !== "string" || !next.startsWith("/")) return home;
  try {
    const url = new URL(next, "http://kweli.invalid");
    if (url.origin !== "http://kweli.invalid" || url.pathname.startsWith("//")) return home;
    return url.pathname + url.search + url.hash;
  } catch {
    return home;
  }
}

/** Loads the page afresh, so nothing from before a login or logout stays on screen. */
export function goTo(path: string) {
  window.location.assign(path);
}

/** Emailed links carry their secret after #, which browsers never send to a server or write in its logs. */
export function tokenFromLink(): string {
  return new URLSearchParams(window.location.hash.slice(1)).get("token") ?? "";
}

export function forgetToken() {
  window.history.replaceState(null, "", window.location.pathname);
}
