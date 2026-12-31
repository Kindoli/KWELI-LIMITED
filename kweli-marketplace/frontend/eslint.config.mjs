import nextVitals from "eslint-config-next/core-web-vitals";
import nextTypescript from "eslint-config-next/typescript";

const config = [
  { ignores: [".next/**", "next-env.d.ts", "coverage/**"] },
  ...nextVitals,
  ...nextTypescript,
  { rules: { "react/no-danger": "error" } }, // blocks a common route for script injection
];

export default config;
