/** Facts for search engines, in the form they agreed on (schema.org). It must repeat only what the page shows. */
export function JsonLd({ data }: { data: object }) {
  // Without this, a title containing "</script>" could end the element and start code of its own
  const json = JSON.stringify({ "@context": "https://schema.org", ...data }).replace(/</g, "\\u003c");
  // eslint-disable-next-line react/no-danger -- the line above makes it safe
  return <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: json }} />;
}
