import { corporateAboutUrl, corporateHomeUrl, corporateNewsUrl, corporatePageUrl } from "./routes";

/** Corporate homepage menu — used on every branch and page. */
export const CORPORATE_NAV_ITEMS = [
  { key: "about", href: corporateAboutUrl },
  { key: "services", href: corporatePageUrl("uslugi") },
  { key: "doctors", href: corporatePageUrl("doctors") },
  { key: "reviews", href: corporatePageUrl("otzyvy-asiakoz-almaty") },
  { key: "prices", href: corporatePageUrl("prices") },
  { key: "news", href: corporateNewsUrl },
  { key: "contacts", href: corporatePageUrl("kontakty") },
];

export function navItemHref(item) {
  if (typeof item.href === "function") return item.href();
  return corporateHomeUrl(item.hash);
}
