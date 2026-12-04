const sources = new Map([
  ["ig", "Instagram"],
  ["instagram", "Instagram"],
  ["threads", "Threads"],
]);

const source = new URLSearchParams(location.search).get("utm_source");
const channel = sources.get(source);

if (channel) {
  for (const link of document.querySelectorAll("a[data-carry-contact-source]")) {
    const destination = new URL(link.href);
    if (destination.origin === location.origin) {
      destination.searchParams.set("utm_source", source);
      link.href = destination.href;
    }
  }

  const contact = document.querySelector("a[data-contact-source]");
  if (contact) {
    const sourceLabel = document.documentElement.lang === "uk" ? "Джерело" : "Found via";
    const separator = contact.href.includes("?") ? "&" : "?";
    contact.href += `${separator}body=${encodeURIComponent(`\n\n${sourceLabel}: ${channel}`)}`;
  }
}
