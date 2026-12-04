import { createSignal } from "solid-js";

const TOKEN_KEY = "stockforge.token";
const EMAIL_KEY = "stockforge.email";

const [token, setToken] = createSignal<string | null>(localStorage.getItem(TOKEN_KEY));
const [email, setEmail] = createSignal<string | null>(localStorage.getItem(EMAIL_KEY));

export function setSession(nextToken: string, nextEmail: string) {
  localStorage.setItem(TOKEN_KEY, nextToken);
  localStorage.setItem(EMAIL_KEY, nextEmail);
  setToken(nextToken);
  setEmail(nextEmail);
}

export function clearSession() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(EMAIL_KEY);
  setToken(null);
  setEmail(null);
}

export { token, email };
