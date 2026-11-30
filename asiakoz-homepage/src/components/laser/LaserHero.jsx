import { useEffect, useState } from "react";
import WhatsAppIcon from "../WhatsAppIcon";
import { useLang } from "../../i18n/LanguageContext";
import { CLINIC, waBookingUrl } from "../../data/contacts";
import {
  isLaserPromoActive,
  getPromoSpots,
  getPromoPriceLabel,
  getPromoOldPriceLabel,
  getPromoUntilLabel,
  LASER_PROMO,
} from "../../data/laserPromo";
import { trackEvent } from "../../lib/analytics";
import { captureUtmFromUrl } from "../../lib/utm";
import { onWhatsAppClick } from "../../lib/whatsapp";
import { assetUrl } from "../../data/reviews";
import { useCity } from "../../context/CityContext";

const CHIP_ROTATE_MS = 4000;

function useDoctorChips(h) {
  if (Array.isArray(h.doctorChips) && h.doctorChips.length > 0) {
    return h.doctorChips;
  }
  return [
    {
      image: h.image || CLINIC.heroImage,
      imageAlt: h.imageAlt || "",
      label: h.doctorChipLabel,
      name: h.doctorChipName,
      stats: h.doctorChipStats,
    },
  ].filter((c) => c.name);
}

function DoctorChipCard({ chip, animate = false }) {
  return (
    <div className={`flex w-full items-center gap-3 ${animate ? "animate-fadeSlide" : ""}`}>
      <img
        src={assetUrl(chip.image)}
        alt={chip.imageAlt || chip.name || ""}
        className="h-14 w-14 shrink-0 rounded-xl object-cover object-[center_18%]"
        width={56}
        height={56}
        loading="eager"
        decoding="async"
      />
      <div className="min-w-0">
        <p className="text-xs font-semibold uppercase tracking-wider text-brand-deep">
          {chip.label}
        </p>
        <p className="truncate text-sm font-bold text-ink">{chip.name}</p>
        <p className="truncate text-xs text-ink-muted">{chip.stats}</p>
      </div>
    </div>
  );
}

export default function LaserHero() {
  const { lang, t } = useLang();
  const { cityId } = useCity();
  const h = t.laserHero || {};
  const active = isLaserPromoActive();
  const until = getPromoUntilLabel(lang);
  const badge = active && until ? (h.badge || "").replace("{until}", until.toUpperCase()) : "";
  const spots = active ? getPromoSpots() : null;
  const priceLabel = getPromoPriceLabel(lang);
  const oldPriceLabel = getPromoOldPriceLabel();
  const chips = useDoctorChips(h);
  const [chipIndex, setChipIndex] = useState(0);

  useEffect(() => {
    captureUtmFromUrl();
    trackEvent("laser_page_view", { language: lang });
  }, [lang]);

  useEffect(() => {
    setChipIndex(0);
  }, [lang]);

  useEffect(() => {
    if (chips.length < 2) return undefined;
    const id = window.setInterval(() => {
      setChipIndex((i) => (i + 1) % chips.length);
    }, CHIP_ROTATE_MS);
    return () => window.clearInterval(id);
  }, [chips.length]);

  const chip = chips[chipIndex] || chips[0];
  const price = getPromoPriceLabel(lang);
  const waHref = waBookingUrl(
    lang,
    lang === "ru"
      ? `Здравствуйте! Хочу узнать, подходит ли мне ${LASER_PROMO.method} по акции ${price}.`
      : `Сәлеметсіз бе! ${LASER_PROMO.method} маған жасай ала ма — акция ${price}.`,
    { branchId: cityId },
  );

  return (
    <section id="promo" className="scroll-mt-24 scroll-mb-28 pb-4 pt-2 sm:pb-8 sm:pt-6">
      <div className="section-container">
        <div className="grid items-start gap-4 lg:grid-cols-[1.1fr_0.9fr] lg:items-center lg:gap-12">
          <div className="min-w-0 max-w-xl">
            {badge && (
              <p className="mb-1.5 inline-flex items-center rounded-full border border-brand/20 bg-brand-soft px-2.5 py-0.5 text-xs font-bold uppercase tracking-wider text-brand">
                {badge}
              </p>
            )}

            <h1 className="font-display text-[1.45rem] font-extrabold leading-[1.18] tracking-tight text-ink [overflow-wrap:anywhere] [hyphens:auto] sm:text-4xl lg:text-[2.5rem]">
              {h.title}
            </h1>

            {active ? (
              <div className="mt-2.5 flex flex-wrap items-end gap-2.5">
                <p className="font-display text-2xl font-extrabold text-brand-dark sm:text-4xl">
                  {priceLabel}
                </p>
                {LASER_PROMO.oldPrice != null && <p className="pb-0.5 text-base font-semibold text-ink-faint line-through sm:text-lg">
                  {oldPriceLabel}
                </p>}
              </div>
            ) : (
              <p className="mt-2.5 text-base font-semibold text-brand-deep sm:text-lg">
                {h.neutralOffer}
              </p>
            )}

            <p className="mt-1.5 text-sm leading-snug text-ink-muted sm:text-base sm:leading-relaxed">
              {h.priceNote}
            </p>

            {h.perks?.length > 0 && (
              <ul className="mt-2 space-y-1">
                {h.perks.map((item) => (
                  <li key={item} className="flex items-start gap-2 text-sm text-ink">
                    <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-brand" aria-hidden />
                    {item}
                  </li>
                ))}
              </ul>
            )}

            {spots != null && (
              <p className="mt-2 text-sm font-semibold text-ink-muted">
                {(h.spotsLabel || "").includes("{n}") ? (
                  <>
                    {(h.spotsLabel || "").split("{n}")[0]}
                    <span className="text-base font-extrabold text-red-600">{spots}</span>
                    {(h.spotsLabel || "").split("{n}")[1]}
                  </>
                ) : (
                  <>
                    {h.spotsLabel}{" "}
                    <span className="text-base font-extrabold text-red-600">{spots}</span>
                  </>
                )}
              </p>
            )}

            <div className="mt-3 flex flex-col gap-2 sm:mt-4 sm:flex-row sm:items-center">
              <a
                href={waHref}
                target="_blank"
                rel="noopener noreferrer"
                onClick={() => {
                  onWhatsAppClick("laser_hero_primary", { language: lang, city: cityId });
                  trackEvent("laser_hero_cta_click", {
                    language: lang,
                    button_location: "hero_primary",
                  });
                }}
                className="btn-primary min-h-11 w-full !py-3 sm:w-auto"
              >
                <WhatsAppIcon className="h-4 w-4" />
                {h.ctaPrimary}
              </a>
              <a
                href={CLINIC.phones[0].href}
                onClick={() =>
                  trackEvent("laser_phone_click", {
                    language: lang,
                    button_location: "hero_secondary",
                  })
                }
                className="btn-outline min-h-11 w-full !py-3 sm:w-auto"
              >
                {h.ctaSecondary}
              </a>
            </div>

            {/* Compact doctor strip — mobile only, auto-rotates */}
            {chip && (
              <div
                className="mt-3 overflow-hidden rounded-2xl border border-ink/[0.06] bg-white p-2.5 shadow-soft sm:hidden"
                aria-live="polite"
              >
                <DoctorChipCard key={`${chip.name}-${chipIndex}`} chip={chip} animate={chipIndex > 0} />
                {chips.length > 1 && (
                  <div className="mt-2 flex justify-center gap-1.5" aria-hidden>
                    {chips.map((c, i) => (
                      <span
                        key={c.name}
                        className={`h-1 rounded-full transition-all duration-300 ${
                          i === chipIndex ? "w-3 bg-brand" : "w-1 bg-ink/15"
                        }`}
                      />
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>

          <div className="relative mx-auto hidden w-full max-w-[260px] sm:block sm:max-w-[320px] lg:mx-0 lg:max-w-none">
            <div className="overflow-hidden rounded-[1.5rem] border border-ink/[0.06] bg-white shadow-float">
              <img
                src={assetUrl(h.image || CLINIC.heroImage)}
                alt={h.imageAlt || ""}
                className="aspect-[4/5] max-h-[360px] w-full object-cover object-[center_18%] sm:aspect-[4/3] sm:max-h-[320px] sm:object-top lg:max-h-none"
                width={720}
                height={900}
                loading="lazy"
                decoding="async"
              />
            </div>
            <div className="absolute -bottom-2 left-2 right-2 rounded-xl border border-ink/[0.06] bg-white/95 p-2.5 shadow-card backdrop-blur-sm sm:left-4 sm:right-auto sm:max-w-xs sm:p-3">
              <p className="text-xs font-semibold uppercase tracking-wider text-brand">
                {h.doctorChipLabel}
              </p>
              <p className="mt-0.5 text-sm font-bold text-ink">{h.doctorChipName}</p>
              <p className="text-xs text-ink-muted">{h.doctorChipStats}</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
