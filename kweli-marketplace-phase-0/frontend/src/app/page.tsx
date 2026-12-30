import { connection } from "next/server";
import { getApiStatus } from "@/lib/health";

// A Server Component: it runs on the server and sends finished HTML to the browser.
export default async function HomePage() {
  await connection(); // check the API on every visit, not once when the site is built
  const status = await getApiStatus();

  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-4 bg-green-950 px-6 text-center">
      <h1 className="text-5xl tracking-widest text-gold-500">KWELI</h1>
      <p className="text-champagne-300">Without Fear.</p>
      <p role="status" className="text-sm text-white">
        API: {status}
      </p>
    </main>
  );
}
