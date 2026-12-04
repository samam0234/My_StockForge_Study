import { Title } from "@solidjs/meta";
import { createMemo, createSignal, Show } from "solid-js";
import RequireAuth from "../components/RequireAuth";
import { searchStocks } from "../lib/resources";

function Results(props: { query: string }) {
  const results = createMemo(async () => searchStocks(props.query));
  return (
    <Show when={results()}>
      {(data) => (
        <section class="mt-6">
          <p class="text-sm text-paper/60">
            {data().results.length}건{data().cached ? " · 캐시" : ""}
            {data().stale ? " · 이전 캐시" : ""}
          </p>
          <Show when={data().results.length > 0} fallback={<p class="mt-3">일치하는 종목이 없습니다.</p>}>
            <ul class="mt-3 divide-y divide-line rounded-2xl border border-line">
              {data().results.map((item) => (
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
      )}
    </Show>
  );
}

function SearchScreen() {
  const [draft, setDraft] = createSignal("");
  const [query, setQuery] = createSignal("");

  function submit(event: SubmitEvent) {
    event.preventDefault();
    setQuery(draft().trim());
  }

  return (
    <main>
      <Title>종목 검색 - StockForge</Title>
      <h1 class="font-display text-4xl">종목 검색</h1>
      <p class="mt-2 text-sm text-paper/70">티커, 회사명, 섹터 이름으로 찾을 수 있습니다. 예: AAPL, NVIDIA, 헬스케어</p>
      <form class="mt-6 flex gap-2" onSubmit={submit}>
        <label class="sr-only" for="stock-query">
          검색어
        </label>
        <input
          id="stock-query"
          value={draft()}
          onInput={(event) => setDraft(event.currentTarget.value)}
          class="w-full rounded-xl border border-line bg-panel px-3 py-2"
          placeholder="AAPL 또는 Apple"
        />
        <button type="submit" class="rounded-full bg-copper px-4 py-2 font-medium text-ink">
          검색
        </button>
      </form>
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
