import { Title } from "@solidjs/meta";
import { useParams } from "@solidjs/router";
import { createMemo, createSignal, Show } from "solid-js";
import PriceChart from "../../components/PriceChart";
import AskBox from "../../components/AskBox";
import RequireAuth from "../../components/RequireAuth";
import { compact, money, signedPercent, tone } from "../../lib/format";
import { sectorLabel, sentimentClass, sentimentLabel } from "../../lib/labels";
import { getNews, getSentiment, getStock } from "../../lib/resources";

function sourceLabel(source: string | null | undefined) {
  if (source === "finbert") return "FinBERT";
  if (source === "lexicon") return "사전 기반 대체";
  if (source === "mixed") return "혼합";
  return "없음";
}

function QuotePanel(props: { symbol: string }) {
  const [interval, setInterval] = createSignal<"1d" | "1wk">("1d");
  const stock = createMemo(async () => getStock(props.symbol, interval()));
  return (
    <Show when={stock()}>
      {(data) => (
        <section>
          <p class="text-sm text-copper">{data().exchange || "시세"}</p>
          <h1 class="font-display text-4xl">
            {data().symbol} <span class="text-2xl text-paper/70">{data().name}</span>
          </h1>
          <p class="mt-3 text-4xl">
            {money(data().price)} <span class={tone(data().change)}>{signedPercent(data().change_percent)}</span>
          </p>
          <p class="mt-2 text-sm text-paper/60">
            {data().cached ? "캐시된 시세" : "방금 받은 시세"}
            {data().stale ? " · 외부 조회에 실패해 이전 값을 보여 줍니다" : ""}
            {data().sector ? ` · ${sectorLabel[data().sector] || data().sector}` : ""}
          </p>
          <dl class="mt-6 grid grid-cols-2 gap-3 text-sm md:grid-cols-4">
            <div class="rounded-2xl border border-line p-3">
              <dt class="text-paper/50">거래량</dt>
              <dd>{compact(data().volume)}</dd>
            </div>
            <div class="rounded-2xl border border-line p-3">
              <dt class="text-paper/50">시가총액</dt>
              <dd>{compact(data().market_cap)}</dd>
            </div>
            <div class="rounded-2xl border border-line p-3">
              <dt class="text-paper/50">고가 / 저가</dt>
              <dd>
                {money(data().day_high)} / {money(data().day_low)}
              </dd>
            </div>
            <div class="rounded-2xl border border-line p-3">
              <dt class="text-paper/50">시가 / 전일</dt>
              <dd>
                {money(data().open)} / {money(data().previous_close)}
              </dd>
            </div>
          </dl>
          <div class="mt-6 flex gap-2">
            <button
              type="button"
              class={["rounded-full px-3 py-1 text-sm", interval() === "1d" ? "bg-copper text-ink" : "border border-line"]}
              onClick={() => setInterval("1d")}
            >
              일봉
            </button>
            <button
              type="button"
              class={["rounded-full px-3 py-1 text-sm", interval() === "1wk" ? "bg-copper text-ink" : "border border-line"]}
              onClick={() => setInterval("1wk")}
            >
              주봉
            </button>
          </div>
          <div class="mt-4 rounded-2xl border border-line bg-panel p-3">
            <PriceChart candles={data().candles} />
          </div>
        </section>
      )}
    </Show>
  );
}

function SentimentPanel(props: { symbol: string }) {
  const sentiment = createMemo(async () => getSentiment(props.symbol));
  const news = createMemo(async () => getNews(props.symbol));
  return (
    <section class="mt-8">
      <h2 class="font-display text-2xl">뉴스와 감성</h2>
      <Show when={sentiment()}>
        {(data) => {
          const summary = () => data().summary;
          const total = () => summary().positive + summary().neutral + summary().negative || 1;
          return (
            <div class="mt-4">
              <p class={`text-xl ${sentimentClass(summary().label)}`}>
                {summary().label ? sentimentLabel[summary().label] : "분석 전"}
                <span class="ml-2 text-sm text-paper/60">
                  {summary().signed_score == null ? "" : summary().signed_score.toFixed(2)} · {sourceLabel(data().source)}
                  {data().cached ? " · 캐시" : ""}
                </span>
              </p>
              <div class="mt-3 flex h-3 overflow-hidden rounded-full bg-white/10" aria-hidden="true">
                <span class="bg-pine" style={{ width: `${(summary().positive / total()) * 100}%` }} />
                <span class="bg-paper/40" style={{ width: `${(summary().neutral / total()) * 100}%` }} />
                <span class="bg-brick" style={{ width: `${(summary().negative / total()) * 100}%` }} />
              </div>
              <p class="mt-2 text-sm text-paper/60">
                긍정 {summary().positive} · 중립 {summary().neutral} · 부정 {summary().negative}
              </p>
            </div>
          );
        }}
      </Show>
      <Show when={news()}>
        {(data) => (
          <ul class="mt-4 space-y-3">
            {data().items.length === 0 ? (
              <li class="text-paper/70">최근 뉴스가 없습니다.</li>
            ) : (
              data().items.map((item) => (
                <li class="rounded-2xl border border-line p-4">
                  <div class="flex flex-wrap items-center justify-between gap-2">
                    <a href={item.url || undefined} class="font-medium" target="_blank" rel="noreferrer">
                      {item.title}
                    </a>
                    <span class={sentimentClass(item.sentiment_label)}>
                      {item.sentiment_label ? sentimentLabel[item.sentiment_label] : "대기"}
                    </span>
                  </div>
                  <p class="mt-2 text-sm text-paper/70">{item.summary || "요약이 없습니다."}</p>
                  <p class="mt-2 text-xs text-paper/50">
                    {item.publisher || "출처 없음"}
                    {item.published_at ? ` · ${item.published_at}` : ""}
                    {item.sentiment_source ? ` · ${sourceLabel(item.sentiment_source)}` : ""}
                  </p>
                </li>
              ))
            )}
          </ul>
        )}
      </Show>
    </section>
  );
}

function StockScreen() {
  const params = useParams<{ symbol: string }>();
  return (
    <main>
      <Title>종목 - StockForge</Title>
      <QuotePanel symbol={params.symbol} />
      <SentimentPanel symbol={params.symbol} />
      <AskBox
        endpoint={`/stocks/${params.symbol}/ask`}
        title="자료로 질문"
        placeholder="이 뉴스에서 반복되는 표현이 있나요?"
        presets={["최근 뉴스를 한글로 요약해 줘", "오늘 시세와 감성을 같이 설명해 줘"]}
      />
      <p class="mt-6 text-sm text-paper/60">
        <a href="/portfolio" class="text-copper">
          포트폴리오
        </a>
        에 이 종목을 수량과 평균 매입가로 넣을 수 있습니다.
      </p>
    </main>
  );
}

export default function StockPage() {
  return (
    <RequireAuth>
      <StockScreen />
    </RequireAuth>
  );
}
