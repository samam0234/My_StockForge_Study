import { createSignal, For, Show } from "solid-js";
import { api } from "../lib/api";
import type { Analysis } from "../lib/types";

export default function AskBox(props: { endpoint: string; title: string; placeholder: string; presets: string[] }) {
  const [draft, setDraft] = createSignal("");
  const [pending, setPending] = createSignal(false);
  const [error, setError] = createSignal("");
  const [result, setResult] = createSignal<Analysis | null>(null);

  async function ask(question: string) {
    const text = question.trim();
    if (text.length < 2) return;
    setPending(true);
    setError("");
    try {
      const answer = await api<Analysis>(props.endpoint, {
        method: "POST",
        body: JSON.stringify({ question: text }),
      });
      setResult(answer);
      setDraft(text);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "분석을 만들지 못했습니다.");
    } finally {
      setPending(false);
    }
  }

  function submit(event: SubmitEvent) {
    event.preventDefault();
    void ask(draft());
  }

  return (
    <section class="mt-8 rounded-3xl border border-line bg-panel p-4">
      <h2 class="font-display text-2xl">{props.title}</h2>
      <p class="mt-1 text-sm text-paper/60">로컬 Gemma 4 E4B가 이미 불러 온 자료만 보고 답합니다. {pending() ? "모델을 실행하는 중…" : ""}</p>
      <div class="mt-3 flex flex-wrap gap-2">
        <For each={props.presets}>
          {(preset) => (
            <button type="button" class="rounded-full border border-line px-3 py-1 text-sm" disabled={pending()} onClick={() => void ask(preset)}>
              {preset}
            </button>
          )}
        </For>
      </div>
      <form class="mt-3 flex flex-col gap-2 sm:flex-row" onSubmit={submit}>
        <input
          value={draft()}
          onInput={(event) => setDraft(event.currentTarget.value)}
          placeholder={props.placeholder}
          class="w-full rounded-xl border border-line bg-ink px-3 py-2"
        />
        <button type="submit" disabled={pending()} class="rounded-full bg-copper px-4 py-2 font-medium text-ink disabled:opacity-60">
          {pending() ? "분석 중…" : "물어보기"}
        </button>
      </form>
      <p class="mt-2 text-sm text-brick" role="alert">{error()}</p>
      <Show when={result()}>
        {(data) => (
          <article class="mt-4 whitespace-pre-wrap text-sm leading-6">
            <p>{data().answer}</p>
            <p class="mt-3 text-xs text-paper/50">
              {data().model}
              {data().cached ? " · 캐시된 답" : " · 방금 생성"}
            </p>
            <p class="mt-2 text-copper">{data().disclaimer}</p>
          </article>
        )}
      </Show>
    </section>
  );
}
