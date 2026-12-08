import { Title } from "@solidjs/meta";
import { createMemo, createSignal, Show } from "solid-js";
import RequireAuth from "../components/RequireAuth";
import { api } from "../lib/api";
import { searchStocks } from "../lib/resources";
import type { GuidedSearch, SearchResponse } from "../lib/types";

function ResultList(props: { data: SearchResponse; note?: string }) {
  return (
    <section class="mt-6">
      <p class="text-sm text-paper/60">
        {props.note ? `${props.note} · ` : ""}
        {props.data.results.length}건{props.data.cached ? " · 캐시" : ""}
        {props.data.stale ? " · 이전 캐시" : ""}
      </p>
      <Show when={props.data.results.length > 0} fallback={<p class="mt-3">일치하는 종목이 없습니다.</p>}>
        <ul class="mt-3 divide-y divide-line rounded-2xl border border-line">
          {props.data.results.map((item) => (
            <li>
              <a href={`/stocks/${item.symbol}`} class="flex items-center justify-between gap-3 px-4 py-3 hover:bg-white/5">
                <span>
                  <span class="font-medium">{item.symbol}</span>
                  <span class="ml-2 text-paper/70">{item.name}</span>
                </span>
                <span class="text-sm text-paper/50">{item.quote_type || item.exchange}</span>
              </a>
            </li>
          ))}
        </ul>
      </Show>
    </section>
  );
}

function Results(props: { query: string }) {
  const results = createMemo(async () => searchStocks(props.query));
  return (
    <Show when={results()}>
      {(data) => <ResultList data={data()} />}
    </Show>
  );
}

function SearchScreen() {
  const [draft, setDraft] = createSignal("");
  const [query, setQuery] = createSignal("");
  const [guided, setGuided] = createSignal<GuidedSearch | null>(null);
  const [pending, setPending] = createSignal(false);
  const [error, setError] = createSignal("");

  function submit(event: SubmitEvent) {
    event.preventDefault();
    setGuided(null);
    setError("");
    setQuery(draft().trim());
  }

  async function guide() {
    const text = draft().trim();
    if (text.length < 2) return;
    setPending(true);
    setError("");
    setQuery("");
    try {
      setGuided(await api<GuidedSearch>("/stocks/search/guide", {
        method: "POST",
        body: JSON.stringify({ question: text }),
      }));
    } catch (caught) {
      setGuided(null);
      setError(caught instanceof Error ? caught.message : "말로 찾기 실패");
    } finally {
      setPending(false);
    }
  }

  return (
    <main>
      <Title>종목 검색 - StockForge</Title>
      <h1 class="font-display text-4xl">종목 검색</h1>
      <p class="mt-2 text-sm text-paper/70">티커로 찾거나, 로컬 Gemma에게 문장을 검색 조건으로 바꾸게 할 수 있습니다.</p>
      <form class="mt-6 flex flex-col gap-2 sm:flex-row" onSubmit={submit}>
        <label class="sr-only" for="stock-query">
          검색어
        </label>
        <input
          id="stock-query"
          value={draft()}
          onInput={(event) => setDraft(event.currentTarget.value)}
          class="w-full rounded-xl border border-line bg-panel px-3 py-2"
          placeholder="AAPL, 또는 배당이 있는 헬스케어"
        />
        <button type="submit" class="rounded-full bg-copper px-4 py-2 font-medium text-ink">
          검색
        </button>
        <button type="button" class="rounded-full border border-line px-4 py-2" disabled={pending()} onClick={() => void guide()}>
          {pending() ? "해석 중…" : "말로 찾기"}
        </button>
      </form>
      <p class="mt-2 text-sm text-brick" role="alert">{error()}</p>
      <Show when={guided()}>
        {(data) => (
          <>
            <p class="mt-4 text-sm text-paper/75">
              {data().interpretation} · {data().model}
              {data().answer_cached ? " · 캐시된 해석" : ""}
            </p>
            <ResultList data={data()} />
          </>
        )}
      </Show>
      <Show when={query()}>
        <Results query={query()} />
      </Show>
    </main>
  );
}

export default function SearchPage() {
  return (
    <RequireAuth>
      <SearchScreen />
    </RequireAuth>
  );
}
