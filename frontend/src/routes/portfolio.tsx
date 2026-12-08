import { Title } from "@solidjs/meta";
import { createMemo, createSignal, For, Show } from "solid-js";
import AskBox from "../components/AskBox";
import RequireAuth from "../components/RequireAuth";
import { api } from "../lib/api";
import { money, shares, signedPercent, tone, weightPercent } from "../lib/format";
import { sentimentClass, sentimentLabel } from "../lib/labels";
import { getPortfolio } from "../lib/resources";
import type { Holding } from "../lib/types";

function AddForm(props: { onAdded: () => void }) {
  const [error, setError] = createSignal("");
  const [pending, setPending] = createSignal(false);

  async function submit(event: SubmitEvent) {
    event.preventDefault();
    const form = event.currentTarget as HTMLFormElement;
    const data = new FormData(form);
    setPending(true);
    setError("");
    try {
      await api("/portfolio/holdings", {
        method: "POST",
        body: JSON.stringify({
          symbol: String(data.get("symbol") || ""),
          quantity: Number(data.get("quantity")),
          avg_price: Number(data.get("avg_price")),
        }),
      });
      form.reset();
      props.onAdded();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "추가에 실패했습니다.");
    } finally {
      setPending(false);
    }
  }

  return (
    <form class="mt-6 grid gap-3 rounded-2xl border border-line bg-panel p-4 md:grid-cols-4" onSubmit={submit}>
      <label class="text-sm">
        티커
        <input name="symbol" required class="mt-1 w-full rounded-xl border border-line bg-ink px-3 py-2 uppercase" />
      </label>
      <label class="text-sm">
        수량
        <input name="quantity" type="number" min="0" step="any" required class="mt-1 w-full rounded-xl border border-line bg-ink px-3 py-2" />
      </label>
      <label class="text-sm">
        평균 매입가
        <input name="avg_price" type="number" min="0" step="any" required class="mt-1 w-full rounded-xl border border-line bg-ink px-3 py-2" />
      </label>
      <button type="submit" disabled={pending()} class="self-end rounded-full bg-copper px-4 py-2 font-medium text-ink disabled:opacity-60">
        {pending() ? "저장 중…" : "추가"}
      </button>
      <p class="text-sm text-brick md:col-span-4" role="alert">{error()}</p>
    </form>
  );
}

function HoldingRow(props: { holding: Holding; onChange: () => void }) {
  const [editing, setEditing] = createSignal(false);
  const [quantity, setQuantity] = createSignal("");
  const [avgPrice, setAvgPrice] = createSignal("");
  const [error, setError] = createSignal("");
  const holding = () => props.holding;

  function openEditor() {
    setQuantity(String(holding().quantity));
    setAvgPrice(String(holding().avg_price));
    setEditing(true);
  }

  async function save(event: SubmitEvent) {
    event.preventDefault();
    setError("");
    try {
      await api(`/portfolio/holdings/${holding().id}`, {
        method: "PUT",
        body: JSON.stringify({
          quantity: Number(quantity()),
          avg_price: Number(avgPrice()),
        }),
      });
      setEditing(false);
      props.onChange();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "수정에 실패했습니다.");
    }
  }

  async function remove() {
    if (!confirm(`${holding().symbol} 보유를 삭제할까요?`)) return;
    setError("");
    try {
      await api(`/portfolio/holdings/${holding().id}`, { method: "DELETE" });
      props.onChange();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "삭제에 실패했습니다.");
    }
  }

  return (
    <li class="px-4 py-3">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <a href={`/stocks/${holding().symbol}`} class="font-medium">
          {holding().symbol} <span class="text-sm text-paper/60">{holding().name}</span>
        </a>
        <span>{shares(holding().quantity)}주 · {money(holding().avg_price)}</span>
        <span>{money(holding().price)}</span>
        <span class={tone(holding().pnl)}>
          {money(holding().pnl)} ({signedPercent(holding().pnl_percent)})
        </span>
        <span>{weightPercent(holding().weight)}</span>
        <span class={sentimentClass(holding().sentiment_label)}>
          {holding().sentiment_label ? sentimentLabel[holding().sentiment_label] : "감성 없음"}
        </span>
        <span class="flex gap-2">
          <button type="button" class="text-sm text-copper" onClick={() => (editing() ? setEditing(false) : openEditor())}>
            수정
          </button>
          <button type="button" class="text-sm text-brick" onClick={remove}>
            삭제
          </button>
        </span>
      </div>
      <Show when={editing()}>
        <form class="mt-3 flex flex-wrap gap-2" onSubmit={save}>
          <input
            name="quantity"
            type="number"
            min="0"
            step="any"
            value={quantity()}
            onInput={(event) => setQuantity(event.currentTarget.value)}
            required
            class="rounded-xl border border-line bg-ink px-3 py-2"
          />
          <input
            name="avg_price"
            type="number"
            min="0"
            step="any"
            value={avgPrice()}
            onInput={(event) => setAvgPrice(event.currentTarget.value)}
            required
            class="rounded-xl border border-line bg-ink px-3 py-2"
          />
          <button type="submit" class="rounded-full bg-copper px-3 py-2 text-sm font-medium text-ink">
            저장
          </button>
        </form>
      </Show>
      <p class="text-sm text-brick">{error()}</p>
    </li>
  );
}

function Table(props: { version: number; onChange: () => void }) {
  const portfolio = createMemo(async () => getPortfolio(props.version));
  return (
    <Show when={portfolio()}>
      {(data) => (
        <section class="mt-8">
          <div class="grid gap-3 sm:grid-cols-3">
            <article class="rounded-2xl border border-line p-4">
              <p class="text-sm text-paper/60">평가금액</p>
              <p class="text-2xl">{money(data().total_market_value)}</p>
            </article>
            <article class="rounded-2xl border border-line p-4">
              <p class="text-sm text-paper/60">손익</p>
              <p class={`text-2xl ${tone(data().total_pnl)}`}>{money(data().total_pnl)}</p>
            </article>
            <article class="rounded-2xl border border-line p-4">
              <p class="text-sm text-paper/60">감성</p>
              <p class={`text-2xl ${sentimentClass(data().sentiment_label)}`}>
                {data().sentiment_label ? sentimentLabel[data().sentiment_label] : "아직 없음"}
              </p>
            </article>
          </div>
          <Show when={data().prices_partial}>
            <p class="mt-3 text-sm text-copper">일부 시세가 비어 있습니다. 비중은 시세를 받은 종목만으로 계산합니다.</p>
          </Show>
          <Show when={data().holdings.length > 0} fallback={<p class="mt-6">보유 종목이 없습니다.</p>}>
            <ul class="mt-4 divide-y divide-line rounded-2xl border border-line">
              <For each={data().holdings}>{(holding) => <HoldingRow holding={holding} onChange={props.onChange} />}</For>
            </ul>
          </Show>
        </section>
      )}
    </Show>
  );
}

function PortfolioScreen() {
  const [version, setVersion] = createSignal(0);
  const bump = () => setVersion((value) => value + 1);
  return (
    <main>
      <Title>포트폴리오 - StockForge</Title>
      <h1 class="font-display text-4xl">포트폴리오</h1>
      <p class="mt-2 text-sm text-paper/70">수량과 평균 매입가를 기록하면 현재가 기준 평가금액, 손익, 비중을 계산합니다.</p>
      <AskBox
        endpoint="/portfolio/ask"
        title="보유 설명"
        placeholder="지금 비중에서 한 종목에 몰린 부분이 있나요?"
        presets={["보유 종목의 비중과 손익을 쉽게 설명해 줘"]}
      />
      <AddForm onAdded={bump} />
      <Table version={version()} onChange={bump} />
    </main>
  );
}

export default function PortfolioPage() {
  return (
    <RequireAuth>
      <PortfolioScreen />
    </RequireAuth>
  );
}
