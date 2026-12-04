import { Show } from "solid-js";
import type { Candle } from "../lib/types";

export default function PriceChart(props: { candles: Candle[] }) {
  const geometry = () => {
    const data = props.candles;
    if (data.length < 2) return null;
    const width = 640;
    const height = 220;
    const pad = 16;
    const min = Math.min(...data.map((item) => item.low));
    const max = Math.max(...data.map((item) => item.high));
    const span = max - min || 1;
    const step = (width - pad * 2) / (data.length - 1);
    const coords = data.map((item, index) => {
      const x = pad + index * step;
      const y = pad + (1 - (item.close - min) / span) * (height - pad * 2);
      return [x, y] as const;
    });
    const line = coords.map(([x, y], index) => `${index === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
    const last = coords[coords.length - 1];
    const first = coords[0];
    const area = `${line} L${last[0].toFixed(1)},${height - pad} L${first[0].toFixed(1)},${height - pad} Z`;
    return {
      width,
      height,
      line,
      area,
      up: data[data.length - 1].close >= data[0].close,
      start: data[0].date,
      end: data[data.length - 1].date,
    };
  };

  return (
    <Show when={geometry()} fallback={<p class="text-sm text-paper/70">차트를 그릴 가격 데이터가 부족합니다.</p>}>
      {(geo) => (
        <figure>
          <svg viewBox={`0 0 ${geo().width} ${geo().height}`} role="img" aria-label="종가 추이" class="w-full">
            <path d={geo().area} fill={geo().up ? "rgb(142 208 170 / 0.18)" : "rgb(224 139 130 / 0.18)"} />
            <path d={geo().line} fill="none" stroke={geo().up ? "#8ed0aa" : "#e08b82"} stroke-width="2.5" />
          </svg>
          <figcaption class="mt-2 flex justify-between text-xs text-paper/60">
            <span>{geo().start}</span>
            <span>{geo().end}</span>
          </figcaption>
        </figure>
      )}
    </Show>
  );
}
