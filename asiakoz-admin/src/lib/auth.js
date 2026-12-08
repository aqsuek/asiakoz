const SESSION_KEY = "asiakoz_admin_session";
const TOKEN_KEY = "asiakoz_github_token";

export function getSession() {
  try {
    const raw = sessionStorage.getItem(SESSION_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function saveSession(session) {
  sessionStorage.setItem(SESSION_KEY, JSON.stringify(session));
}

export function clearSession() {
  sessionStorage.removeItem(SESSION_KEY);
  sessionStorage.removeItem(TOKEN_KEY);
}

export function isAuthed() {
  return Boolean(getSession()?.ok);
}

// The admin no longer holds a GitHub token (it was public in /admin/config.json).
// Saving doctors/news from the admin is off; edits go through the repo.
export function getGithubToken() {
  return "";
}

export function canWriteToGithub() {
  return Boolean(getGithubToken());
}

export function verifyCredentials(username, password) {
  const expectedUser = import.meta.env.VITE_ADMIN_LOGIN || "aqsuek";
  const expectedPass = import.meta.env.VITE_ADMIN_PASSWORD || "asiakoz";
  return username.trim() === expectedUser && password === expectedPass;
}

export async function login(username, password) {
  if (!verifyCredentials(username, password)) return false;
  saveSession({ ok: true });
  return true;
}

export function logout() {
  clearSession();
}
