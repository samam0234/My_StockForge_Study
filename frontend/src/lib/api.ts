import { clearSession, token } from "./session";

export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

function apiBase() {
  return (import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000").replace(/\/$/, "");
}

async function errorMessage(response: Response) {
  try {
    const body = (await response.json()) as { detail?: unknown };
    if (typeof body.detail === "string") return body.detail;
    if (Array.isArray(body.detail)) {
      const text = body.detail
        .map((item) => (item && typeof item === "object" && "msg" in item ? String(item.msg) : ""))
        .filter(Boolean)
        .join(" ");
      if (text) return text;
    }
  } catch {
    // 응답 본문이 JSON이 아니면 상태 코드만 보여 줍니다.
  }
  return `요청에 실패했습니다. (${response.status})`;
}

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers);
  headers.set("Accept", "application/json");
  if (options.body && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
  const current = token();
  if (current) headers.set("Authorization", `Bearer ${current}`);

  let response: Response;
  try {
    response = await fetch(`${apiBase()}${path}`, { ...options, headers });
  } catch {
    throw new ApiError(0, "API 서버에 연결하지 못했습니다. 백엔드가 실행 중인지 확인하세요.");
  }

  if (!response.ok) {
    const message = await errorMessage(response);
    if (response.status === 401 && !path.startsWith("/auth/")) clearSession();
    throw new ApiError(response.status, message);
  }
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}
