import WhatsAppIcon from "./WhatsAppIcon";
import { useLang } from "../i18n/LanguageContext";
import { CLINIC, waBookingUrl } from "../data/contacts";
import { IS_HOME, IS_LASER } from "../lib/branch";
import { showsPhoneCta } from "../lib/contactPolicy";
import { useCity } from "../context/CityContext";
import {
  branchAddress,
  branchCityName,
  branchHeroImage,
  phoneHref,
} from "../data/branches";
import { trackEvent } from "../lib/analytics";
import { RATINGS_2GIS } from "../data/ratings";

export default function Hero() {
  const { lang, t } = useLang();
  const { cityId, branch } = useCity();

  const phoneHrefValue = phoneHref(branch.phoneTel);
  const showPhone = showsPhoneCta(cityId);
  const waHref = waBookingUrl(lang, "", { branchId: cityId });
  const cityLabel = branchCityName(branch, lang);
  const address = branchAddress(branch, lang);
  const typeLabel = lang === "ru" ? CLINIC.typeRu : CLINIC.typeKz;
  const heroImage =
    IS_LASER && cityId === "almaty"
      ? "images/clinic-almaty-laser.png"
      : branchHeroImage(cityId);

  return (
    <section className="relative overflow-hidden pb-8 pt-5 sm:pb-14 sm:pt-10">
      <div
        className="pointer-events-none absolute -right-32 top-0 h-[420px] w-[420px] rounded-full bg-brand/[0.07] blur-3xl"
        aria-hidden
      />
      <div
        className="pointer-events-none absolute -left-24 bottom-0 h-[280px] w-[280px] rounded-full bg-brand-deep/[0.05] blur-3xl"
        aria-hidden
      />

      <div className="section-container">
        <div className="grid items-center gap-8 lg:grid-cols-[1.05fr_0.95fr] lg:gap-14">
          <div className="min-w-0 max-w-xl">
            <p className="section-eyebrow mb-3 sm:mb-5">
              {IS_HOME
                ? lang === "ru"
                  ? "АЛМАТЫ · АКТАУ · ШЫМКЕНТ"
                  : "АЛМАТЫ · АҚТАУ · ШЫМКЕНТ"
                : CLINIC.city}
            </p>
            <h1 className="font-display text-[clamp(1.65rem,5.6vw,2.2rem)] font-extrabold leading-[1.12] tracking-tight text-ink sm:text-4xl lg:text-[2.75rem]">
              {t.hero.title}
            </h1>
            <p className="mt-3 text-[15px] font-medium leading-relaxed text-brand-deep sm:mt-5 sm:text-lg">
              {t.hero.subtitle}
            </p>
            <p className="mt-2.5 text-[14px] leading-relaxed text-ink-muted sm:mt-3 sm:text-base">
              {t.hero.text}
            </p>
            {IS_HOME && t.hero.badge && (
              <p className="mt-3 inline-flex rounded-full border border-brand/25 bg-brand-soft px-3 py-1 text-xs font-semibold text-brand">
                {t.hero.badge}
              </p>
            )}

            <div className="mt-6 flex flex-col gap-2.5 sm:mt-8 sm:flex-row sm:items-center sm:gap-3">
              <a
                href={waHref}
                target="_blank"
                rel="noopener noreferrer"
                onClick={() =>
                  trackEvent("whatsapp_click", {
                    city: cityId,
                    button_location: "hero",
                    page_url: window.location.href,
                  })
                }
                className="btn-primary"
              >
                <WhatsAppIcon className="h-4 w-4" />
                {t.hero.wa}
              </a>
              {showPhone && (
                <a
                  href={phoneHrefValue}
                  onClick={() =>
                    trackEvent("phone_click", {
                      city: cityId,
                      button_location: "hero",
                      page_url: window.location.href,
                    })
                  }
                  className="btn-outline"
                >
                  {t.hero.call}
                </a>
              )}
            </div>

            {RATINGS_2GIS[cityId] && (
              <a
                href={RATINGS_2GIS[cityId].url}
                target="_blank"
                rel="noopener noreferrer"
                className="mt-4 inline-flex items-center gap-2 rounded-full border border-ink/[0.08] bg-white px-3.5 py-2 text-sm text-ink-muted shadow-soft"
              >
                <span className="font-bold text-[#E8A200]" aria-hidden>★</span>
                <span>
                  <b className="text-ink">{RATINGS_2GIS[cityId].rating}</b>{" "}
                  {lang === "ru"
                    ? `на 2ГИС · ${RATINGS_2GIS[cityId].count} оценок пациентов`
                    : `2ГИС-те · ${RATINGS_2GIS[cityId].count} пациент бағасы`}
                </span>
              </a>
            )}
          </div>

          <div className="relative">
            <div className="overflow-hidden rounded-[1.75rem] border border-ink/[0.06] bg-white shadow-soft sm:rounded-[2rem] sm:shadow-float">
              <img
                src={`${import.meta.env.BASE_URL}${heroImage}`}
                alt={t.hero.imageAlt}
                className="aspect-[4/3] w-full object-cover object-center"
                width={800}
                height={600}
                fetchPriority="high"
              />
            </div>
            <div className="absolute -bottom-3 left-3 right-3 rounded-[1.25rem] border border-ink/[0.06] bg-white/95 p-3.5 shadow-soft backdrop-blur-sm sm:-bottom-4 sm:left-6 sm:right-auto sm:max-w-xs sm:p-4">
              <p className="text-xs font-semibold uppercase tracking-wider text-brand sm:text-xs">
                {typeLabel}
              </p>
              <p className="mt-1 text-sm font-bold text-ink">{cityLabel}</p>
              <p className="mt-0.5 text-sm text-ink-muted">{address}</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
