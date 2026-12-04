import { Title } from "@solidjs/meta";
import { createMemo, createSignal, For, Show } from "solid-js";
import RequireAuth from "../components/RequireAuth";
import { api } from "../lib/api";
import { horizonLabel, riskLabel, sectorLabel } from "../lib/labels";
import type { Profile } from "../lib/types";

function loadProfile() {
  return api<Profile>("/profile");
}

function ProfileForm(props: { initial: Profile }) {
  const [risk, setRisk] = createSignal(props.initial.risk_tolerance);
  const [horizon, setHorizon] = createSignal(props.initial.investment_horizon);
  const [sectors, setSectors] = createSignal<string[]>(props.initial.preferred_sectors);
  const [message, setMessage] = createSignal("");
  const [error, setError] = createSignal("");
  const [pending, setPending] = createSignal(false);

  function toggle(sector: string, checked: boolean) {
    setSectors((current) => (checked ? [...current, sector] : current.filter((item) => item !== sector)));
  }

  async function submit(event: SubmitEvent) {
    event.preventDefault();
    setPending(true);
    setError("");
    setMessage("");
    try {
      await api<Profile>("/profile", {
        method: "PUT",
        body: JSON.stringify({
          risk_tolerance: risk(),
          investment_horizon: horizon(),
          preferred_sectors: sectors(),
        }),
      });
      setMessage("저장했습니다.");
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "저장에 실패했습니다.");
    } finally {
      setPending(false);
    }
  }

  return (
    <form class="mt-6 space-y-6" onSubmit={submit}>
      <fieldset>
        <legend class="text-sm text-paper/70">위험 성향</legend>
        <div class="mt-2 flex flex-wrap gap-2">
          <For each={["low", "medium", "high"] as const}>
            {(value) => (
              <label class="rounded-full border border-line px-3 py-1">
                <input
                  type="radio"
                  name="risk"
                  class="mr-2"
                  checked={risk() === value}
                  onChange={() => setRisk(value)}
                />
                {riskLabel[value]}
              </label>
            )}
          </For>
        </div>
      </fieldset>
      <label class="block text-sm">
        투자 기간
        <select
          class="mt-1 rounded-xl border border-line bg-panel px-3 py-2"
          value={horizon()}
          onChange={(event) => setHorizon(event.currentTarget.value as Profile["investment_horizon"])}
        >
          <For each={["short", "medium", "long"] as const}>
            {(value) => <option value={value}>{horizonLabel[value]}</option>}
          </For>
        </select>
      </label>
      <fieldset>
        <legend class="text-sm text-paper/70">관심 섹터</legend>
        <div class="mt-2 grid gap-2 sm:grid-cols-2">
          <For each={props.initial.sectors}>
            {(sector) => (
              <label class="rounded-xl border border-line px-3 py-2 text-sm">
                <input
                  type="checkbox"
                  class="mr-2"
                  checked={sectors().includes(sector)}
                  onChange={(event) => toggle(sector, event.currentTarget.checked)}
                />
                {sectorLabel[sector] || sector}
              </label>
            )}
          </For>
        </div>
      </fieldset>
      <button type="submit" disabled={pending()} class="rounded-full bg-copper px-4 py-2 font-medium text-ink disabled:opacity-60">
        {pending() ? "저장 중…" : "저장"}
      </button>
      <p class="text-sm text-pine">{message()}</p>
      <p class="text-sm text-brick" role="alert">{error()}</p>
    </form>
  );
}

function ProfileScreen() {
  const profile = createMemo(async () => loadProfile());
  return (
    <main class="max-w-2xl">
      <Title>프로필 - StockForge</Title>
      <h1 class="font-display text-4xl">위험 성향</h1>
      <p class="mt-2 text-sm text-paper/70">추천은 이 답과 보유 비중, 뉴스 감성을 규칙으로 섞어 참고 문장을 만듭니다.</p>
      <Show when={profile()}>{(data) => <ProfileForm initial={data()} />}</Show>
    </main>
  );
}

export default function ProfilePage() {
  return (
    <RequireAuth>
      <ProfileScreen />
    </RequireAuth>
  );
}
