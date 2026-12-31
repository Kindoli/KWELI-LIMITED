import axeCore from "axe-core";

/** Automatic accessibility check. Colours are checked in a real browser, because jsdom does not draw. */
export const axe = (element: Element) => axeCore.run(element, { rules: { "color-contrast": { enabled: false } } });
