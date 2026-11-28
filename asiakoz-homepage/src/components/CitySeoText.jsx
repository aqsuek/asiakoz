import { useLang } from "../i18n/LanguageContext";
import { CITY_SEO } from "../data/citySeo";
import { BRANCH } from "../lib/branch";

/** Plain text block about the branch: doctor, prices, address, links to services. */
export default function CitySeoText() {
  const { lang } = useLang();
  const data = CITY_SEO[BRANCH]?.[lang === "ru" ? "ru" : "kz"];
  if (!data) return null;

  return (
    <section id="about-city" className="scroll-mt-24 py-7 sm:py-10">
      <div className="section-container">
        <div className="mx-auto max-w-3xl">
          <h2 className="section-title text-[1.4rem] sm:text-3xl">{data.title}</h2>
          {data.paragraphs.map((p) => (
            <p key={p.slice(0, 40)} className="mt-3 text-[15px] leading-relaxed text-ink-muted sm:text-base">
              {p}
            </p>
          ))}
          <h3 className="mt-6 font-display text-lg font-bold text-ink">{data.linksTitle}</h3>
          <ul className="mt-3 flex flex-wrap gap-2">
            {data.links.map((l) => (
              <li key={l.href}>
                <a
                  href={l.href}
                  className="inline-flex min-h-[40px] items-center rounded-full border border-brand/25 bg-brand-soft px-4 text-sm font-semibold text-brand-deep hover:border-brand"
                >
                  {l.text}
                </a>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}
