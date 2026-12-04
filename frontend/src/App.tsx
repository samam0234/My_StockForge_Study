import { Title } from "@solidjs/meta";
import { useLocation, useNavigate } from "@solidjs/router";
import { Errored, Loading, Show } from "solid-js";
import { Router } from "./router";
import { clearSession, email, token } from "./lib/session";
import "./app.css";

const links = [
  { href: "/", label: "대시보드" },
  { href: "/search", label: "검색" },
  { href: "/portfolio", label: "포트폴리오" },
  { href: "/recommendations", label: "추천" },
  { href: "/profile", label: "프로필" },
];

function NavLink(props: { href: string; label: string }) {
  const location = useLocation();
  const active = () =>
    props.href === "/"
      ? location.pathname === "/"
      : location.pathname === props.href || location.pathname.startsWith(`${props.href}/`);
  return (
    <a
      href={props.href}
      aria-current={active() ? "page" : undefined}
      class={[
        "rounded-full px-3 py-1 text-sm",
        active() ? "bg-white/10 text-copper" : "text-paper/75 hover:text-paper",
      ]}
    >
      {props.label}
    </a>
  );
}

function Header() {
  const navigate = useNavigate();
  return (
    <header class="border-b border-line">
      <div class="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-4">
        <a href="/" class="font-display text-2xl font-bold tracking-tight">
          StockForge
        </a>
        <Show
          when={token()}
          fallback={
            <a href="/login" class="rounded-full border border-line px-3 py-1 text-sm">
              로그인
            </a>
          }
        >
          <nav class="flex flex-wrap items-center gap-1" aria-label="주요">
            {links.map((link) => (
              <NavLink href={link.href} label={link.label} />
            ))}
          </nav>
          <div class="flex items-center gap-3 text-sm">
            <span class="text-paper/70">{email()}</span>
            <button
              type="button"
              class="rounded-full bg-copper px-3 py-1 font-medium text-ink"
              onClick={() => {
                clearSession();
                navigate("/");
              }}
            >
              로그아웃
            </button>
          </div>
        </Show>
      </div>
    </header>
  );
}

export default function App() {
  return (
    <Router>
      {(props) => (
        <div class="flex min-h-screen flex-col">
          <Title>StockForge</Title>
          <Header />
          <div class="mx-auto w-full max-w-6xl flex-1 px-4 py-8">
            <Errored
              fallback={(error) => {
                const value = error();
                const message = value instanceof Error ? value.message : "요청을 처리하지 못했습니다.";
                return (
                  <main>
                    <h1 class="font-display text-3xl">화면을 열지 못했습니다</h1>
                    <p class="mt-3 text-paper/80">{message}</p>
                  </main>
                );
              }}
            >
              <Loading fallback={<main class="text-paper/70">불러오는 중…</main>}>{props.children}</Loading>
            </Errored>
          </div>
          <footer class="border-t border-line px-4 py-4 text-center text-sm text-paper/75">
            <p>본 서비스는 투자 권유가 아니며 교육·참고용입니다.</p>
            <p class="mt-1">시세와 뉴스는 지연되거나 틀릴 수 있고, 감성 분석은 참고용이며 주가 예측이 아닙니다.</p>
          </footer>
        </div>
      )}
    </Router>
  );
}
