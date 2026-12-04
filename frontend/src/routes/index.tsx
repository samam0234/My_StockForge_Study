import { Title } from "@solidjs/meta";
import { createMemo, Show } from "solid-js";
import { getPortfolio } from "../lib/resources";
import { money, signedPercent, tone, weightPercent } from "../lib/format";
import { sentimentClass, sentimentLabel } from "../lib/labels";
import { token } from "../lib/session";

function Landing() {
  return (
    <main class="grid gap-8 lg:grid-cols-[1.3fr_0.7fr]">
      <Title>StockForge</Title>
      <section>
        <p class="text-sm tracking-[0.18em] text-copper">학습용 시세 · 감성 · 비중</p>
        <h1 class="mt-3 font-display text-5xl leading-tight">종목을 찾고, 뉴스의 결을 읽고, 비중을 살펴봅니다.</h1>
        <p class="mt-4 max-w-xl text-paper/75">
          StockForge는 관심 종목의 시세와 뉴스 감성을 캐시해서 보여주고, 위험 성향에 맞춘 비중 참고를 정리하는 데모입니다.
        </p>
        <div class="mt-6 flex gap-3">
          <a href="/register" class="rounded-full bg-copper px-4 py-2 font-medium text-ink">
            시작하기
          </a>
          <a href="/login" class="rounded-full border border-line px-4 py-2">
            로그인
          </a>
        </div>
      </section>
      <aside class="rounded-3xl border border-line bg-panel p-5">
        <h2 class="font-display text-2xl">이 화면에서 하는 일</h2>
        <ul class="mt-4 space-y-3 text-sm text-paper/80">
          <li>티커와 회사명으로 종목을 찾습니다.</li>
          <li>일봉·주봉과 최근 뉴스를 봅니다.</li>
          <li>FinBERT 또는 대체 사전으로 감성 라벨을 붙입니다.</li>
          <li>보유 수량과 평균 매입가로 평가손익을 계산합니다.</li>
        </ul>
      </aside>
    </main>
  );
}

function Dashboard() {
  const portfolio = createMemo(async () => getPortfolio(0));
  return (
    <main>
      <Title>대시보드 - StockForge</Title>
      <h1 class="font-display text-4xl">대시보드</h1>
      <Show when={portfolio()}>
        {(data) => (
          <>
            <section class="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
              <article class="rounded-2xl border border-line bg-panel p-4">
                <p class="text-sm text-paper/60">평가금액</p>
                <p class="mt-2 text-2xl">{money(data().total_market_value)}</p>
              </article>
              <article class="rounded-2xl border border-line bg-panel p-4">
                <p class="text-sm text-paper/60">평가손익</p>
                <p class={`mt-2 text-2xl ${tone(data().total_pnl)}`}>{money(data().total_pnl)}</p>
                <p class={tone(data().total_pnl_percent)}>{signedPercent(data().total_pnl_percent)}</p>
              </article>
              <article class="rounded-2xl border border-line bg-panel p-4">
                <p class="text-sm text-paper/60">매입금액</p>
                <p class="mt-2 text-2xl">{money(data().total_cost)}</p>
              </article>
              <article class="rounded-2xl border border-line bg-panel p-4">
                <p class="text-sm text-paper/60">포트폴리오 감성</p>
                <p class={`mt-2 text-2xl ${sentimentClass(data().sentiment_label)}`}>
                  {data().sentiment_label ? sentimentLabel[data().sentiment_label] : "아직 없음"}
                </p>
                <p class="text-sm text-paper/60">
                  {data().sentiment_score == null ? "종목 감성 분석 후 집계됩니다." : data().sentiment_score.toFixed(2)}
                </p>
              </article>
            </section>
            <Show when={data().prices_partial}>
              <p class="mt-4 text-sm text-copper">일부 종목 시세를 가져오지 못해 합계 손익을 비웠습니다.</p>
            </Show>
            <section class="mt-8">
              <div class="flex items-end justify-between gap-3">
                <h2 class="font-display text-2xl">보유 종목</h2>
                <a href="/portfolio" class="text-sm text-copper">
                  관리로 이동
                </a>
              </div>
              <Show
                when={data().holdings.length > 0}
                fallback={<p class="mt-4 text-paper/70">아직 보유 종목이 없습니다. 검색에서 종목을 확인한 뒤 추가하세요.</p>}
              >
                <ul class="mt-4 divide-y divide-line rounded-2xl border border-line">
                  {data().holdings.map((holding) => (
                    <li class="flex flex-wrap items-center justify-between gap-3 px-4 py-3">
                      <a href={`/stocks/${holding.symbol}`} class="font-medium">
                        {holding.symbol}
                        <span class="ml-2 text-sm text-paper/60">{holding.name}</span>
                      </a>
                      <span class="text-sm text-paper/70">{weightPercent(holding.weight)}</span>
                      <span class={tone(holding.pnl)}>{money(holding.pnl)}</span>
                      <span class={sentimentClass(holding.sentiment_label)}>
                        {holding.sentiment_label ? sentimentLabel[holding.sentiment_label] : "감성 없음"}
                      </span>
                    </li>
                  ))}
                </ul>
              </Show>
            </section>
          </>
        )}
      </Show>
    </main>
  );
}

export default function Home() {
  return (
    <Show when={token()} fallback={<Landing />}>
      <Dashboard />
    </Show>
  );
}
