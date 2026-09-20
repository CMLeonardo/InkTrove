export interface UserResponse {
  id: string;
  email: string;
}

export interface ErrorResponse {
  detail: string;
}

export class ApiError extends Error {
  status: number;

  constructor(status: number, detail: string) {
    super(detail);
    this.status = status;
  }
}

function apiBaseUrl(): string {
  return process.env.NEXT_PUBLIC_API_BASE_URL ?? 'http://localhost:8000';
}

async function parseErrorDetail(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as ErrorResponse;
    return body.detail ?? 'Erro inesperado.';
  } catch {
    return 'Erro inesperado.';
  }
}

/**
 * Autentica o usuario. O cookie de sessao HttpOnly e definido pelo backend via
 * Set-Cookie - nunca e lido ou manipulado pelo JavaScript do frontend.
 */
export async function login(email: string, password: string): Promise<UserResponse> {
  const response = await fetch(`${apiBaseUrl()}/api/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify({ email, password }),
  });

  if (!response.ok) {
    throw new ApiError(response.status, await parseErrorDetail(response));
  }

  return (await response.json()) as UserResponse;
}

export async function logout(): Promise<void> {
  const response = await fetch(`${apiBaseUrl()}/api/auth/logout`, {
    method: 'POST',
    credentials: 'include',
  });

  if (!response.ok && response.status !== 401) {
    throw new ApiError(response.status, await parseErrorDetail(response));
  }
}

/**
 * Fonte de verdade da sessao no frontend (nunca o middleware - ver plan.md
 * secao Autoridade de autenticacao). cache: 'no-store' garante que o botao
 * "voltar" do navegador apos logout force uma nova verificacao server-side.
 */
export async function getCurrentUser(
  cookieHeader?: string,
): Promise<UserResponse | null> {
  const response = await fetch(`${apiBaseUrl()}/api/auth/me`, {
    method: 'GET',
    credentials: 'include',
    cache: 'no-store',
    headers: cookieHeader ? { cookie: cookieHeader } : undefined,
  });

  if (response.status === 401) {
    return null;
  }

  if (!response.ok) {
    throw new ApiError(response.status, await parseErrorDetail(response));
  }

  return (await response.json()) as UserResponse;
}
