import { Title } from "@solidjs/meta";
import { createMemo, Show } from "solid-js";
import RequireAuth from "../components/RequireAuth";
import { weightPercent } from "../lib/format";
import { actionLabel, horizonLabel, riskLabel, sectorLabel, sentimentClass, sentimentLabel } from "../lib/labels";
import { getRecommendation } from "../lib/resources";
import type { Advice } from "../lib/types";

function AdviceList(props: { title: string; items: Advice[]; empty: string }) {
  return (
    <section class="mt-8">
      <h2 class="font-display text-2xl">{props.title}</h2>
      <Show when={props.items.length > 0} fallback={<p class="mt-3 text-paper/70">{props.empty}</p>}>
        <ul class="mt-3 space-y-3">
          {props.items.map((item) => (
            <li class="rounded-2xl border border-line bg-panel p-4">
              <div class="flex flex-wrap items-center justify-between gap-2">
                <a href={`/stocks/${item.symbol}`} class="font-medium">
                  {item.symbol} <span class="text-paper/60">{item.name}</span>
                </a>
                <span class="text-sm text-copper">{actionLabel[item.action]}</span>
              </div>
              <p class="mt-2 text-sm text-paper/80">{item.reason}</p>
              <p class="mt-2 text-xs text-paper/50">
                {sectorLabel[item.sector] || item.sector} · 비중 {weightPercent(item.weight)} ·{" "}
                <span class={sentimentClass(item.sentiment_label)}>
                  {item.sentiment_label ? sentimentLabel[item.sentiment_label] : "감성 없음"}
                </span>
              </p>
            </li>
          ))}
        </ul>
      </Show>
    </section>
  );
}

function RecommendationScreen() {
  const recommendation = createMemo(async () => getRecommendation(0));
  return (
    <main>
      <Title>추천 - StockForge</Title>
      <h1 class="font-display text-4xl">비중 참고</h1>
      <Show when={recommendation()}>
        {(data) => (
          <>
            <p class="mt-3 max-w-2xl text-paper/80">{data().summary}</p>
            <p class="mt-2 text-sm text-paper/60">
              {riskLabel[data().risk_tolerance]} · {horizonLabel[data().investment_horizon]}
              {data().preferred_sectors.length
                ? ` · ${data().preferred_sectors.map((sector) => sectorLabel[sector] || sector).join(", ")}`
                : " · 관심 섹터 없음"}
            </p>
            <p class="mt-4 text-sm text-copper">{data().disclaimer}</p>
            <AdviceList title="보유 비중" items={data().adjustments} empty="손볼 비중이 없습니다." />
            <AdviceList title="관심 후보" items={data().candidates} empty="조건에 맞는 후보가 없습니다." />
          </>
        )}
      </Show>
    </main>
  );
}

export default function RecommendationsPage() {
  return (
    <RequireAuth>
      <RecommendationScreen />
    </RequireAuth>
  );
}
