export interface UserResponse {
  id: string;
  email: string;
}

export interface ErrorResponse {
  detail: string;
}

export type ConsentStatus = 'pendente' | 'aceito' | 'recusado' | 'revogado';

export interface ClientListItem {
  id: string;
  full_name: string;
  phone: string | null;
  whatsapp: string | null;
  email: string | null;
  is_active: boolean;
  created_at: string;
}

export interface ClientListPage {
  items: ClientListItem[];
  total: number;
  page: number;
  page_size: number;
}

export interface AnamnesisResponse {
  allergies: string | null;
  skin_notes: string | null;
  healing_notes: string | null;
  medications: string | null;
  other_notes: string | null;
  updated_at: string;
}

export interface ConsentResponse {
  status: ConsentStatus;
  consented_at: string | null;
  term_version: string | null;
  note: string | null;
  updated_at: string;
}

export interface ClientDetailResponse {
  id: string;
  full_name: string;
  social_name: string | null;
  birth_date: string | null;
  phone: string | null;
  whatsapp: string | null;
  email: string | null;
  address: string | null;
  city: string | null;
  state: string | null;
  general_notes: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  anamnesis: AnamnesisResponse | null;
  consent: ConsentResponse | null;
}

export interface DuplicateWarningResponse {
  detail: string;
  possible_duplicates: ClientListItem[];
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
export async function getCurrentUser(cookieHeader?: string): Promise<UserResponse | null> {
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

// --- Clientes (Fase 02) ------------------------------------------------------

export interface ClientCreateInput {
  full_name: string;
  social_name?: string | null;
  birth_date?: string | null;
  phone?: string | null;
  whatsapp?: string | null;
  email?: string | null;
  address?: string | null;
  city?: string | null;
  state?: string | null;
  general_notes?: string | null;
  confirm_duplicate?: boolean;
}

export type ClientUpdateInput = Partial<Omit<ClientCreateInput, 'confirm_duplicate'>>;

export type CreateClientResult =
  | { status: 'created'; client: ClientDetailResponse }
  | { status: 'duplicate'; warning: DuplicateWarningResponse };

/**
 * Cria um cliente (US1). Uma possivel duplicidade (FR-023) nunca bloqueia a
 * operacao silenciosamente: e devolvida como resultado ('duplicate'), nao
 * lancada como erro, para que a UI possa exibir o alerta e reenviar com
 * confirm_duplicate=true caso o usuario confirme.
 */
export async function createClient(input: ClientCreateInput): Promise<CreateClientResult> {
  const response = await fetch(`${apiBaseUrl()}/api/clients`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify(input),
  });

  if (response.status === 409) {
    return { status: 'duplicate', warning: (await response.json()) as DuplicateWarningResponse };
  }

  if (!response.ok) {
    throw new ApiError(response.status, await parseErrorDetail(response));
  }

  return { status: 'created', client: (await response.json()) as ClientDetailResponse };
}

export interface ListClientsParams {
  q?: string;
  page?: number;
  page_size?: number;
}

export async function listClients(params: ListClientsParams = {}): Promise<ClientListPage> {
  const searchParams = new URLSearchParams();
  if (params.q) searchParams.set('q', params.q);
  if (params.page) searchParams.set('page', String(params.page));
  if (params.page_size) searchParams.set('page_size', String(params.page_size));
  const query = searchParams.toString();

  const response = await fetch(`${apiBaseUrl()}/api/clients${query ? `?${query}` : ''}`, {
    method: 'GET',
    credentials: 'include',
    cache: 'no-store',
  });

  if (!response.ok) {
    throw new ApiError(response.status, await parseErrorDetail(response));
  }

  return (await response.json()) as ClientListPage;
}

/** Retorna null quando o cliente nao existe (404), mesmo padrao de getCurrentUser. */
export async function getClient(
  clientId: string,
  cookieHeader?: string,
): Promise<ClientDetailResponse | null> {
  const response = await fetch(`${apiBaseUrl()}/api/clients/${clientId}`, {
    method: 'GET',
    credentials: 'include',
    cache: 'no-store',
    headers: cookieHeader ? { cookie: cookieHeader } : undefined,
  });

  if (response.status === 404) {
    return null;
  }

  if (!response.ok) {
    throw new ApiError(response.status, await parseErrorDetail(response));
  }

  return (await response.json()) as ClientDetailResponse;
}

export async function updateClient(
  clientId: string,
  input: ClientUpdateInput,
): Promise<ClientDetailResponse> {
  const response = await fetch(`${apiBaseUrl()}/api/clients/${clientId}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify(input),
  });

  if (!response.ok) {
    throw new ApiError(response.status, await parseErrorDetail(response));
  }

  return (await response.json()) as ClientDetailResponse;
}

export async function deactivateClient(clientId: string): Promise<ClientDetailResponse> {
  const response = await fetch(`${apiBaseUrl()}/api/clients/${clientId}/deactivate`, {
    method: 'POST',
    credentials: 'include',
  });

  if (!response.ok) {
    throw new ApiError(response.status, await parseErrorDetail(response));
  }

  return (await response.json()) as ClientDetailResponse;
}

export async function activateClient(clientId: string): Promise<ClientDetailResponse> {
  const response = await fetch(`${apiBaseUrl()}/api/clients/${clientId}/activate`, {
    method: 'POST',
    credentials: 'include',
  });

  if (!response.ok) {
    throw new ApiError(response.status, await parseErrorDetail(response));
  }

  return (await response.json()) as ClientDetailResponse;
}

export interface AnamnesisInput {
  allergies?: string | null;
  skin_notes?: string | null;
  healing_notes?: string | null;
  medications?: string | null;
  other_notes?: string | null;
}

export async function upsertClientAnamnesis(
  clientId: string,
  input: AnamnesisInput,
): Promise<AnamnesisResponse> {
  const response = await fetch(`${apiBaseUrl()}/api/clients/${clientId}/anamnesis`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify(input),
  });

  if (!response.ok) {
    throw new ApiError(response.status, await parseErrorDetail(response));
  }

  return (await response.json()) as AnamnesisResponse;
}

export interface ConsentInput {
  status: ConsentStatus;
  consented_at?: string | null;
  term_version?: string | null;
  note?: string | null;
}

export async function upsertClientConsent(
  clientId: string,
  input: ConsentInput,
): Promise<ConsentResponse> {
  const response = await fetch(`${apiBaseUrl()}/api/clients/${clientId}/consent`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify(input),
  });

  if (!response.ok) {
    throw new ApiError(response.status, await parseErrorDetail(response));
  }

  return (await response.json()) as ConsentResponse;
}
