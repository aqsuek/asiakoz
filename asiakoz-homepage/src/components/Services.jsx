import { useEffect, useState } from "react";
import Icon from "./Icon";
import WhatsAppIcon from "./WhatsAppIcon";
import { useLang } from "../i18n/LanguageContext";
import { waBookingUrl } from "../data/contacts";
import { IS_HOME } from "../lib/branch";
import { useCity } from "../context/CityContext";
import { trackEvent } from "../lib/analytics";

const HOME_PREVIEW = 6;

/** Only paths that exist on asiakoz.com — missing city pages open the in-app modal. */
const SERVICE_PAGES = {
  laser: { almaty: "/laser/", aqtau: "/lazer-aktau/", shymkent: "/lazer-shymkent/" },
  cataract: {
    almaty: "/katarakta-almaty/",
    aqtau: "/katarakta-aktau/",
    shymkent: "/katarakta-shymkent/",
  },
  vitrectomy: {
    almaty: "/vitrektomiya-almaty/",
    aqtau: "/vitrektomiya-aktau/",
    shymkent: "/vitrektomiya-shymkent/",
  },
  strabismus: {
    almaty: "/kosoglazie/",
    aqtau: "/kosoglazie-aktau/",
    shymkent: "/kosoglazie-shymkent/",
  },
  glaucoma: {
    almaty: "/glaukoma-almaty/",
    aqtau: "/glaukoma-aktau/",
    shymkent: "/glaukoma-shymkent/",
  },
  retina: { almaty: "/setchatka-almaty/" },
  kids: {
    almaty: "/deti-almaty/",
    aqtau: "/deti-aktau/",
    shymkent: "/deti-shymkent/",
  },
  diagnostics: {
    almaty: "/diagnostika-almaty/",
    aqtau: "/diagnostika-aktau/",
    shymkent: "/diagnostika-shymkent/",
  },
};

function serviceHref(id, city) {
  return SERVICE_PAGES[id]?.[city] || null;
}

/** Laser method differs by branch, so the laser card links every branch page. */
const LASER_CITY_LINKS = [
  { href: "/laser/", kkHref: "/kk/laser/", ru: "Алматы", kk: "Алматы" },
  { href: "/lazer-aktau/", kkHref: "/kk/lazer-aktau/", ru: "Актау", kk: "Ақтау" },
  { href: "/lazer-shymkent/", kkHref: "/kk/lazer-shymkent/", ru: "Шымкент", kk: "Шымкент" },
];

function filterBranchServices(items) {
  return items;
}

export default function Services() {
  const { lang, t } = useLang();
  const { cityId } = useCity();
  const [active, setActive] = useState(null);

  useEffect(() => {
    if (!active) return undefined;
    const onKey = (e) => {
      if (e.key === "Escape") setActive(null);
    };
    document.body.style.overflow = "hidden";
    window.addEventListener("keydown", onKey);
    return () => {
      document.body.style.overflow = "";
      window.removeEventListener("keydown", onKey);
    };
  }, [active]);

  const allItems = filterBranchServices(t.services.items || [], cityId);
  const items = IS_HOME ? allItems.slice(0, HOME_PREVIEW) : allItems;
  const service = active ? allItems.find((item) => item.id === active) : null;
  const city = cityId;


  const openService = (id) => {
    setActive(id);
    trackEvent("service_open", {
      service_id: id,
      city: cityId,
      page_url: window.location.href,
    });
  };

  return (
    <section id="services" className="scroll-mt-header bg-surface-muted py-8 sm:py-12">
      <div className="section-container">
        <div className="mx-auto mb-5 max-w-2xl text-center sm:mb-8">
          <h2 className="section-title text-[1.35rem] sm:text-3xl">{t.services.title}</h2>
          <p className="mt-2 text-sm text-ink-muted sm:text-base">{t.services.subtitle}</p>
        </div>

        <div className="grid gap-2 sm:grid-cols-2 sm:gap-4 lg:grid-cols-3">
          {items.map((item) => (
            <article
              key={item.id}
              className={`flex border border-ink/[0.06] bg-white shadow-soft transition-all duration-300 hover:border-brand/20 ${
                IS_HOME
                  ? "flex-row items-start gap-3 rounded-2xl p-3.5 sm:flex-col sm:gap-0 sm:rounded-[1.5rem] sm:p-6"
                  : "flex-row items-start gap-3 rounded-2xl p-3.5 hover:-translate-y-0.5 hover:shadow-card sm:flex-col sm:gap-0 sm:rounded-3xl sm:p-6"
              }`}
            >
              <div
                className={`flex shrink-0 items-center justify-center rounded-xl bg-brand text-white sm:mb-3 sm:rounded-2xl ${
                  IS_HOME ? "h-9 w-9 sm:h-12 sm:w-12" : "h-9 w-9 sm:mb-4 sm:h-11 sm:w-11"
                }`}
              >
                <Icon name={item.icon} className="h-4 w-4 sm:h-5 sm:w-5" />
              </div>
              <div className="min-w-0 flex-1">
                <h3 className="text-[15px] font-bold leading-snug text-ink sm:text-lg">
                  {item.title}
                </h3>
                <p className="mt-0.5 text-xs leading-snug text-ink-muted sm:mt-1.5 sm:flex-1 sm:text-sm">
                  {item.short}
                </p>
                {item.id === "laser" ? (
                  <p className="mt-1 flex flex-wrap gap-x-3 text-xs font-semibold sm:text-sm">
                    {LASER_CITY_LINKS.map((l) => (
                      <a key={l.href} href={lang === "kz" ? l.kkHref : l.href} className="text-brand hover:underline">
                        {lang === "kz" ? l.kk : l.ru}
                      </a>
                    ))}
                  </p>
                ) : null}
                {serviceHref(item.id, city) ? (
                  <a
                    href={serviceHref(item.id, city)}
                    className="btn-ghost mt-1 min-h-[40px] self-start !px-0 text-sm sm:mt-3"
                  >
                    {t.services.more}
                    <Icon name="arrow" className="h-3.5 w-3.5 sm:h-4 sm:w-4" />
                  </a>
                ) : (
                  <button
                    type="button"
                    onClick={() => openService(item.id)}
                    className="btn-ghost mt-1 min-h-[40px] self-start !px-0 text-sm sm:mt-3"
                  >
                    {t.services.more}
                    <Icon name="arrow" className="h-3.5 w-3.5 sm:h-4 sm:w-4" />
                  </button>
                )}
              </div>
            </article>
          ))}
        </div>

        {IS_HOME && allItems.length > HOME_PREVIEW && (
          <div className="mt-5 flex justify-center">
            <a
              href="/uslugi/"
              className="btn-outline min-h-11 !px-5 !py-2.5 text-sm"
            >
              {t.services.showAll}
            </a>
          </div>
        )}
      </div>

      {service && (
        <div
          className="fixed inset-0 z-[60] flex items-end justify-center bg-ink/40 p-4 backdrop-blur-sm sm:items-center"
          onClick={() => setActive(null)}
          role="presentation"
        >
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="service-modal-title"
            className="max-h-[85vh] w-full max-w-xl overflow-y-auto rounded-[1.75rem] border border-ink/[0.06] bg-white p-6 shadow-float sm:p-8"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="mb-4 flex items-start justify-between gap-4">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-brand-soft text-brand">
                <Icon name={service.icon} className="h-5 w-5" />
              </div>
              <button
                type="button"
                onClick={() => setActive(null)}
                className="inline-flex h-11 w-11 items-center justify-center rounded-full border border-ink/10 text-ink-muted hover:text-ink"
                aria-label={t.services.close}
              >
                <Icon name="close" className="h-4 w-4" />
              </button>
            </div>
            <h3 id="service-modal-title" className="text-xl font-bold text-ink">
              {service.title}
            </h3>
            <p className="mt-3 text-[15px] leading-relaxed text-ink-muted">{service.detail}</p>
            {service.points?.length > 0 && (
              <ul className="mt-4 space-y-2.5">
                {service.points.map((point) => (
                  <li
                    key={point}
                    className="flex gap-2.5 rounded-2xl border border-ink/[0.06] bg-surface-muted/70 px-3.5 py-2.5 text-sm leading-relaxed text-ink"
                  >
                    <span
                      className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-brand"
                      aria-hidden="true"
                    />
                    <span>{point}</span>
                  </li>
                ))}
              </ul>
            )}
            <a
              href={waBookingUrl(
                lang,
                lang === "ru" ? `Услуга: ${service.title}` : `Қызмет: ${service.title}`,
                { branchId: cityId },
              )}
              target="_blank"
              rel="noopener noreferrer"
              onClick={() =>
                trackEvent("whatsapp_click", {
                  city: cityId,
                  service: service.title,
                  button_location: "service_modal",
                  page_url: window.location.href,
                })
              }
              className="btn-primary mt-6 w-full"
            >
              <WhatsAppIcon className="h-4 w-4" />
              {t.services.book}
            </a>
          </div>
        </div>
      )}
    </section>
  );
}
