import { Title } from "@solidjs/meta";

export default function NotFound() {
  return (
    <main>
      <Title>없는 페이지 - StockForge</Title>
      <h1 class="font-display text-4xl">페이지를 찾지 못했습니다</h1>
      <p class="mt-3">
        <a href="/" class="text-copper">
          대시보드로 돌아가기
        </a>
      </p>
    </main>
  );
}
