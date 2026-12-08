import { getStoredUtm } from "./utm";
import { reportWhatsAppConversion } from "./whatsapp";

const EVENT_ALIASES = {
  whatsapp_click: "organic_whatsapp_click",
  phone_click: "organic_phone_click",
  form_submit: "appointment_submit",
  form_success: "appointment_submit",
};

const SESSION_KEY = "asiakoz_session_id";
// Site events go to Supabase (AsiaKoz Analytics, table site_events). The key is the
// public "publishable" key: it can only insert into site_events (RLS), nothing else.
const SUPABASE_URL = "https://kuovnefojyjxuquidbvn.supabase.co/rest/v1/site_events";
const SUPABASE_KEY = "sb_publishable_jirQzjltMTCttJrPJ-ekgA_GzFZ_HM1";
// column -> max length (same limits as the table's checks)
const EVENT_FIELDS = {
  event: 60,
  page_path: 300,
  session_id: 60,
  city: 30,
  language: 10,
  referrer: 500,
  utm_source: 120,
  utm_medium: 120,
  utm_campaign: 200,
  button_location: 120,
};


function sessionId() {
  try {
    let id = sessionStorage.getItem(SESSION_KEY);
    if (!id) {
      id = `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
      sessionStorage.setItem(SESSION_KEY, id);
    }
    return id;
  } catch {
    return undefined;
  }
}

function sendToAdmin(payload) {
  const body = {
    ...payload,
    session_id: sessionId(),
    referrer: typeof document !== "undefined" ? document.referrer : undefined,
  };

  const row = {};
  Object.keys(EVENT_FIELDS).forEach((key) => {
    const value = body[key];
    if (value !== undefined && value !== null && value !== "") row[key] = String(value).slice(0, EVENT_FIELDS[key]);
  });
  if (row.event) {
    fetch(SUPABASE_URL, {
      method: "POST",
      headers: {
        apikey: SUPABASE_KEY,
        "Content-Type": "application/json",
        Prefer: "return=minimal",
      },
      body: JSON.stringify(row),
      keepalive: true,
    }).catch(() => {});
  }

  const endpoint = import.meta.env.VITE_ANALYTICS_ENDPOINT;
  if (!endpoint) return;
  const secret = import.meta.env.VITE_ANALYTICS_SECRET;
  fetch(endpoint, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(secret ? { "X-Track-Secret": secret } : {}),
    },
    body: JSON.stringify(body),
    keepalive: true,
  }).catch(() => {});
}

/**
 * Push analytics events without PII (no name/phone/diagnosis).
 * Accepts legacy event names and also emits required organic_* aliases.
 */
export function trackEvent(eventName, payload = {}) {
  if (typeof window === "undefined") return;

  const safe = { ...payload };
  delete safe.name;
  delete safe.phone;
  delete safe.phone_number;
  delete safe.diagnosis;
  delete safe.message;
  delete safe.email;

  const utm = getStoredUtm();
  const base = {
    event: eventName,
    page_path: window.location.pathname,
    language:
      safe.language ||
      (typeof document !== "undefined" ? document.documentElement.lang : undefined),
    ...utm,
    ...safe,
  };

  window.dataLayer = window.dataLayer || [];
  window.dataLayer.push(base);

  if (eventName === "whatsapp_click" || eventName === "booking_click" || eventName === "laser_booking_click") {
    reportWhatsAppConversion();
  }

  const alias = EVENT_ALIASES[eventName];
  if (alias && alias !== eventName) {
    window.dataLayer.push({ ...base, event: alias });
  }

  sendToAdmin(base);
}

export function trackPageView(extra = {}) {
  trackEvent("page_view", extra);
}
