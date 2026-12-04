import { Title } from "@solidjs/meta";
import { useNavigate } from "@solidjs/router";
import { createEffect, createSignal } from "solid-js";
import { api } from "../lib/api";
import { setSession, token } from "../lib/session";
import type { TokenResponse } from "../lib/types";

export default function Login() {
  const navigate = useNavigate();
  const [error, setError] = createSignal("");
  const [pending, setPending] = createSignal(false);
  createEffect(
    () => token(),
    (current) => {
      if (current) navigate("/", { replace: true });
    },
  );

  async function submit(event: SubmitEvent) {
    event.preventDefault();
    const form = new FormData(event.currentTarget as HTMLFormElement);
    setPending(true);
    setError("");
    try {
      const session = await api<TokenResponse>("/auth/login", {
        method: "POST",
        body: JSON.stringify({
          email: String(form.get("email") || ""),
          password: String(form.get("password") || ""),
        }),
      });
      setSession(session.access_token, session.email);
      navigate("/");
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "로그인에 실패했습니다.");
    } finally {
      setPending(false);
    }
  }

  return (
    <main class="mx-auto max-w-md">
      <Title>로그인 - StockForge</Title>
      <h1 class="font-display text-4xl">로그인</h1>
      <form class="mt-6 space-y-4" onSubmit={submit}>
        <label class="block text-sm">
          이메일
          <input name="email" type="email" autocomplete="email" required class="mt-1 w-full rounded-xl border border-line bg-panel px-3 py-2" />
        </label>
        <label class="block text-sm">
          비밀번호
          <input name="password" type="password" autocomplete="current-password" required class="mt-1 w-full rounded-xl border border-line bg-panel px-3 py-2" />
        </label>
        <button type="submit" disabled={pending()} class="rounded-full bg-copper px-4 py-2 font-medium text-ink disabled:opacity-60">
          {pending() ? "확인 중…" : "로그인"}
        </button>
        <p class="text-sm text-brick" role="alert">{error()}</p>
      </form>
      <p class="mt-6 text-sm text-paper/70">
        계정이 없으면 <a href="/register" class="text-copper">회원가입</a>
      </p>
    </main>
  );
}
