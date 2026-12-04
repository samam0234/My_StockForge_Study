import { Title } from "@solidjs/meta";
import { useNavigate } from "@solidjs/router";
import { createEffect, createSignal } from "solid-js";
import { api } from "../lib/api";
import { setSession, token } from "../lib/session";
import type { TokenResponse } from "../lib/types";

export default function Register() {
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
    const password = String(form.get("password") || "");
    const confirm = String(form.get("confirm") || "");
    if (password !== confirm) {
      setError("비밀번호가 서로 다릅니다.");
      return;
    }
    setPending(true);
    setError("");
    try {
      const session = await api<TokenResponse>("/auth/register", {
        method: "POST",
        body: JSON.stringify({
          email: String(form.get("email") || ""),
          password,
        }),
      });
      setSession(session.access_token, session.email);
      navigate("/profile");
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "회원가입에 실패했습니다.");
    } finally {
      setPending(false);
    }
  }

  return (
    <main class="mx-auto max-w-md">
      <Title>회원가입 - StockForge</Title>
      <h1 class="font-display text-4xl">회원가입</h1>
      <p class="mt-2 text-sm text-paper/70">비밀번호는 8자 이상입니다. 가입 후 위험 성향을 입력합니다.</p>
      <form class="mt-6 space-y-4" onSubmit={submit}>
        <label class="block text-sm">
          이메일
          <input name="email" type="email" autocomplete="email" required class="mt-1 w-full rounded-xl border border-line bg-panel px-3 py-2" />
        </label>
        <label class="block text-sm">
          비밀번호
          <input name="password" type="password" autocomplete="new-password" minLength={8} maxLength={72} required class="mt-1 w-full rounded-xl border border-line bg-panel px-3 py-2" />
        </label>
        <label class="block text-sm">
          비밀번호 확인
          <input name="confirm" type="password" autocomplete="new-password" minLength={8} maxLength={72} required class="mt-1 w-full rounded-xl border border-line bg-panel px-3 py-2" />
        </label>
        <button type="submit" disabled={pending()} class="rounded-full bg-copper px-4 py-2 font-medium text-ink disabled:opacity-60">
          {pending() ? "만드는 중…" : "계정 만들기"}
        </button>
        <p class="text-sm text-brick" role="alert">{error()}</p>
      </form>
    </main>
  );
}
