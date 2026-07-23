import { tokenStorage } from "./tokenStorage";
import type { RegisterData, TokenResponse, User } from "../types/auth";

export interface HealthResponse {
  status: string;
  database: string;
}

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

async function parseError(response: Response): Promise<ApiError> {
  let message = `Erro ${response.status}`;
  try {
    const body = await response.json();
    if (typeof body.detail === "string") message = body.detail;
  } catch {
    /* corpo não-JSON, mantém mensagem padrão */
  }
  return new ApiError(response.status, message);
}

let refreshing: Promise<boolean> | null = null;

async function tryRefresh(): Promise<boolean> {
  refreshing ??= (async () => {
    const refresh = tokenStorage.getRefresh();
    if (!refresh) return false;
    const response = await fetch("/api/auth/refresh", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refresh }),
    });
    if (!response.ok) {
      tokenStorage.clear();
      return false;
    }
    const body: TokenResponse = await response.json();
    tokenStorage.save(body.access_token, body.refresh_token);
    return true;
  })().finally(() => {
    refreshing = null;
  });
  return refreshing;
}

export async function apiFetch<T>(path: string, options: RequestInit = {}, retry = true): Promise<T> {
  const headers = new Headers(options.headers);
  if (options.body) headers.set("Content-Type", "application/json");
  const access = tokenStorage.getAccess();
  if (access) headers.set("Authorization", `Bearer ${access}`);

  const response = await fetch(path, { ...options, headers });

  if (response.status === 401 && retry && (await tryRefresh())) {
    return apiFetch<T>(path, options, false);
  }
  if (!response.ok) throw await parseError(response);
  if (response.status === 204) return undefined as T;
  return response.json();
}

export const getHealth = () => apiFetch<HealthResponse>("/api/health");

export const authApi = {
  async register(data: RegisterData): Promise<User> {
    const body = await apiFetch<TokenResponse>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify(data),
    });
    tokenStorage.save(body.access_token, body.refresh_token);
    return body.user;
  },

  async login(email: string, senha: string): Promise<User> {
    const body = await apiFetch<TokenResponse>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, senha }),
    });
    tokenStorage.save(body.access_token, body.refresh_token);
    return body.user;
  },

  async logout(): Promise<void> {
    const refresh = tokenStorage.getRefresh();
    if (refresh) {
      await apiFetch("/api/auth/logout", {
        method: "POST",
        body: JSON.stringify({ refresh_token: refresh }),
      }).catch(() => undefined);
    }
    tokenStorage.clear();
  },

  me: () => apiFetch<User>("/api/auth/me"),
};
