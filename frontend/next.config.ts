import type { NextConfig } from "next";

const config: NextConfig = {
  output: "standalone", // a small production image with only the files it needs
  poweredByHeader: false,
  // Windows drives do not tell Linux containers when a file changes, so look for changes once a second.
  watchOptions: process.env.DEV_POLLING === "true" ? { pollIntervalMs: 1000 } : undefined,
};

export default config;
