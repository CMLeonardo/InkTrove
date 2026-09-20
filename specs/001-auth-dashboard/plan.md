# Implementation Plan: MVP - Login, Autenticação e Dashboard

**Branch**: `001-auth-dashboard` | **Date**: 2026-09-20 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-auth-dashboard/spec.md`

## Summary

Entregar o MVP de autenticação do InkTrove: login com e-mail/senha para o único usuário
(tatuador) previamente cadastrado no PostgreSQL, sessão segura via cookie `HttpOnly` +
`Secure`, logout explícito, proteção de todas as rotas privadas, rate limiting de
tentativas de login e um dashboard pós-login que confirma a sessão ativa e exibe cards
não-funcionais das fases futuras do roadmap. Abordagem técnica: sessão server-side
(token opaco em cookie `HttpOnly`+`Secure`, **hash SHA-256 do token** validado contra a
tabela `sessions` no PostgreSQL) em vez de JWT stateless, para permitir revogação
imediata no logout com a menor complexidade possível (Princípio VII), em uma stack
FastAPI + Next.js + PostgreSQL rodando em container único (Docker Desktop), conforme
constitution. Esta revisão do plano reforça quatro pontos de segurança adicionais:
(1) o middleware do Next.js é apenas uma checagem de conveniência de navegação, nunca a
autoridade de autenticação; (2) proteção CSRF simples via `SameSite=Lax` +
validação de `Origin`/`Referer`; (3) atributos completos do cookie de sessão, incluindo
o prefixo `__Host-`; (4) o token de sessão nunca é persistido em texto puro — apenas seu
hash SHA-256.

## Technical Context

**Language/Version**: Python 3.12 (backend), TypeScript 5.x em modo strict (frontend,
Next.js 14+ com App Router)

**Primary Dependencies**: FastAPI, SQLAlchemy 2.x (async, driver `asyncpg`), Alembic
(migrations), `argon2-cffi` (hashing de senha Argon2id), `hashlib` (stdlib, SHA-256 do
token de sessão), `secrets` (stdlib, geração do token de sessão), Pydantic v2
(schemas/contratos), Next.js + React 18, `next/middleware` (checagem preliminar e
não-autoritativa de presença do cookie de sessão)

**Storage**: PostgreSQL (tabelas `users` e `sessions`, migrations via Alembic)

**Testing**: `pytest` + `pytest-asyncio` + `httpx` (unit e integração de backend,
incluindo testes específicos de autenticação exigidos pelo Princípio VI — ver
`Constitution Check`); Vitest + React Testing Library (componentes de frontend)

**Target Platform**: Docker Desktop, container único com Next.js + FastAPI + PostgreSQL
gerenciados por `supervisord`, ambiente de desenvolvimento local

**Project Type**: Web application (frontend Next.js + backend FastAPI desacoplados via
HTTP, conforme Princípio III)

**Performance Goals**: Login completo (submit → dashboard renderizado) em menos de 10s
em condições normais de rede (SC-001); sem metas de alta escala (single-user)

**Constraints**:

- Cookie de sessão com atributos completos e centralizados em configuração de ambiente
  (ver [Security Architecture § Cookie de sessão](#cookie-de-sessão)); nome de produção
  usa prefixo `__Host-`.
- Middleware do Next.js **não** é autoridade de autenticação — apenas melhora a
  navegação verificando a *presença* do cookie; a validação efetiva de sessão é sempre
  feita pelo FastAPI contra o PostgreSQL (ver
  [Security Architecture § Autoridade de autenticação](#autoridade-de-autenticação)).
- Proteção CSRF obrigatória em toda rota mutável (`POST`/`PUT`/`PATCH`/`DELETE`) via
  `SameSite=Lax` + validação de `Origin`/`Referer` (ver
  [Security Architecture § CSRF](#proteção-csrf)).
- Token de sessão gerado com `secrets.token_urlsafe` (mínimo 256 bits de entropia) e
  **nunca** armazenado em texto puro — apenas `SHA-256(token)` é persistido em
  `sessions.token_hash` (ver
  [Security Architecture § Armazenamento do token](#armazenamento-do-token-de-sessão)).
- Sessão expira por **inatividade deslizante** (sliding expiration) de 2h — não é uma
  duração fixa (FR-010; ver
  [Security Architecture § Expiração por inatividade](#expiração-por-inatividade-sliding-expiration)).
- Rate limiting de login (5 tentativas falhas → bloqueio de 10 min, FR-011) deve ser
  **transacional/concorrente-seguro** via `SELECT ... FOR UPDATE` na linha do usuário
  (ver [Security Architecture § Rate limiting](#rate-limiting-transacional)).
- Nenhuma resposta de API pode expor hash de senha, token de sessão, `token_hash`,
  detalhes internos de sessão ou stack traces (FR-004, FR-009, SC-003, SC-005).
- CORS restrito à origem do frontend (`FRONTEND_ORIGIN`), sem `*`.

**Scale/Scope**: Single-user (um único tatuador, inserido manualmente no banco); escopo
estritamente limitado a login, autenticação, dashboard, logout e proteção de rotas —
nenhuma funcionalidade de fases futuras do roadmap (Clientes, Tatuagens, Galeria,
Financeiro, Estoque, Aftercare)

## Security Architecture

Esta seção consolida as decisões de segurança detalhadas em `research.md`, de forma que
o `/speckit-tasks` não precise tomar decisões arquiteturais adicionais.

### Fluxo de requisição e autoridade de autenticação

```text
Browser
   │  __Host-inktrove_session (cookie HttpOnly+Secure)
   ▼
Next.js Middleware
   │  Cookie de sessão existe?
   ├── NÃO → redireciona para /login (quando rota privada)
   └── SIM → permite continuar (NÃO autentica — apenas navegação)
                ▼
           FastAPI
                │  Auth dependency: extrai token do cookie,
                │  calcula SHA-256(token), valida CSRF (rotas mutáveis)
                ▼
           PostgreSQL
                │  SELECT sessions WHERE token_hash = SHA-256(token)
                │  AND revoked_at IS NULL AND expires_at > now()
                │  JOIN users WHERE users.is_active = true
                ▼
       Sessão válida?
        ├── SIM → autorizado; last_activity_at/expires_at renovados (sliding)
        └── NÃO → 401 (API) — o frontend trata o 401 redirecionando para /login
```

O middleware do Next.js **não deve, em nenhuma circunstância, ser tratado como prova de
autenticação**. Ele apenas evita um flash de conteúdo privado / round-trip
desnecessário quando não há cookie algum. A decisão de autorização real acontece
exclusivamente no FastAPI, a cada requisição, contra o estado em PostgreSQL. Isso cobre
o edge case de sessão expirada/revogada/usuário inativo mesmo com o cookie ainda
presente no browser (ex.: botão "voltar", sessão expirada por inatividade).

### Cookie de sessão

| Atributo | Produção | Desenvolvimento local (HTTP) |
|---|---|---|
| `Name` | `__Host-inktrove_session` | `inktrove_session` (sem prefixo — ver nota abaixo) |
| `HttpOnly` | `true` | `true` |
| `Secure` | `true` | `false` (somente quando necessário para rodar via HTTP local) |
| `SameSite` | `Lax` | `Lax` |
| `Path` | `/` | `/` |
| `Domain` | não definido | não definido |

O prefixo `__Host-` é uma restrição imposta pelo próprio navegador: um cookie com esse
prefixo só é aceito se `Secure=true`, `Path=/` e **sem** atributo `Domain`. Como o
ambiente de desenvolvimento local roda sobre HTTP simples (sem TLS), `Secure=false` é
necessário para que o cookie funcione — e, nesse caso, o prefixo `__Host-` **não pode
ser usado** (o navegador rejeitaria o cookie). Por isso o nome do cookie também é
parametrizado por ambiente, nunca hardcoded:

```env
SESSION_COOKIE_NAME=__Host-inktrove_session   # produção
SESSION_COOKIE_SECURE=true                    # produção
SESSION_COOKIE_SAMESITE=Lax

# desenvolvimento local (.env local, não versionado)
SESSION_COOKIE_NAME=inktrove_session
SESSION_COOKIE_SECURE=false
SESSION_COOKIE_SAMESITE=Lax
```

Toda a leitura desses valores é centralizada em `backend/src/config.py`
(`Settings`), nunca espalhada em literais pelo código. **Melhoria futura** (fora de
escopo deste MVP, não é requisito): habilitar HTTPS local (ex.: certificado
self-signed/mkcert) para permitir `Secure=true` e o prefixo `__Host-` também em
desenvolvimento.

### Proteção CSRF

- **Camada 1 — `SameSite=Lax`**: já bloqueia o cookie de sessão em navegação
  cross-site iniciada por terceiros na maioria dos vetores (formulários automáticos,
  `<img>`, `fetch` cross-origin), exceto navegação top-level `GET`.
- **Camada 2 — validação de `Origin`/`Referer`**: aplicada como dependency FastAPI
  (`verify_csrf`, em `backend/src/dependencies/csrf.py`) anexada explicitamente às
  rotas mutáveis desta feature: `POST /api/auth/login` e `POST /api/auth/logout`
  (únicos endpoints `POST`/`PUT`/`PATCH`/`DELETE` do MVP). `GET /api/auth/me` não
  precisa de proteção CSRF (método seguro, sem efeito colateral).
- **Headers utilizados**: `Origin` como fonte primária; se ausente, cai para `Referer`
  (extraindo o esquema+host+porta). O valor obtido é comparado exatamente contra
  `FRONTEND_ORIGIN` (a mesma origem já usada na allowlist de CORS).
- **Comportamento quando `Origin`/`Referer` é inválido ou ausente**: a requisição é
  **rejeitada com `403`** e corpo de erro genérico (mesmo formato estruturado de erro
  das demais rotas), *antes* de qualquer lógica de autenticação/rate limiting ser
  executada (fail-closed). Navegadores modernos sempre enviam `Origin` em requisições
  `POST` (mesma origem ou cross-origin), então isso não quebra o fluxo legítimo do
  frontend Next.js — apenas requisições forjadas por terceiros ou chamadas manuais sem
  esses headers.
- **Testes**: `backend/tests/unit/test_csrf_service.py` (origem válida aceita; origem
  inválida rejeitada; ausência de `Origin` e `Referer` rejeitada) e
  `backend/tests/integration/test_auth_api.py` (requisição `POST /api/auth/logout` com
  `Origin` forjado retorna `403`; com `Origin` correto, prossegue normalmente).
- Nenhum token CSRF adicional, armazenamento server-side extra ou Redis é introduzido —
  a estratégia usa apenas headers já presentes na requisição HTTP (Princípio VII).

### Armazenamento do token de sessão

```text
Browser                     FastAPI                       PostgreSQL
   │  token aleatório           │                              │
   │  (secrets.token_urlsafe)   │                              │
   ├────────────────────────────►                              │
   │  HttpOnly Cookie           │  SHA-256(token)               │
   │                            ├──────────────────────────────►
   │                            │                    sessions.token_hash (UNIQUE)
```

O backend gera o token de sessão com `secrets.token_urlsafe(32)` (256 bits de entropia).
O cookie enviado ao browser contém o token original. O PostgreSQL armazena **apenas**
`SHA-256(token)` em `sessions.token_hash` (coluna `UNIQUE`, indexada). Na validação, o
backend recalcula `SHA-256` do token recebido no cookie e busca por igualdade exata na
coluna `token_hash`.

Isso significa que um eventual vazamento/dump do banco de dados **não** expõe
credenciais de sessão utilizáveis: o valor armazenado (`token_hash`) não pode ser
reapresentado como cookie para se passar por uma sessão válida, da mesma forma que um
hash de senha não pode ser reapresentado como senha. O token em texto puro existe
apenas em trânsito (cookie do browser) e na memória do processo FastAPI durante a
requisição — nunca é retornado em respostas JSON e nunca é escrito em log.

### Expiração por inatividade (sliding expiration)

FR-010 ("sessão expira após 2h sem requisições autenticadas") é implementado como
**sliding expiration**, não como duração fixa de 2h a partir da criação:

- `sessions.expires_at` é calculado como `last_activity_at + 2h`.
- A cada requisição autenticada **válida**, em uma única instrução `UPDATE`:
  `last_activity_at = now()`, `expires_at = now() + 2h`.
- Uma sessão é válida se, e somente se, **todas** as condições abaixo forem verdadeiras:
  ```text
  sessão existe (token_hash encontrado)
  AND revoked_at IS NULL
  AND now() < expires_at
  AND usuário existe
  AND usuário.is_active = true
  ```
- Logout define `revoked_at = now()` imediatamente (a sessão passa a ser inválida
  independentemente de `expires_at`) e o backend instrui o browser a remover o cookie
  (`Set-Cookie` com `Max-Age=0`/data no passado).

### Rate limiting transacional

A atualização de `users.failed_login_attempts` / `users.locked_until` ocorre dentro de
uma única transação por tentativa de login, usando `SELECT ... FOR UPDATE` na linha do
usuário antes de ler/decidir o novo estado — isso serializa tentativas concorrentes
para a **mesma conta** (aceitável e até desejável em um MVP single-user) e evita a
condição de corrida onde duas requisições simultâneas leem o mesmo contador e
sobrescrevem uma à outra:

```text
BEGIN;
SELECT failed_login_attempts, locked_until FROM users WHERE id = :id FOR UPDATE;
-- validação de locked_until e da senha acontece com a linha travada
-- login inválido:  UPDATE users SET failed_login_attempts = failed_login_attempts + 1,
--                   locked_until = CASE WHEN failed_login_attempts + 1 >= 5
--                                        THEN now() + interval '10 minutes' ELSE locked_until END
--                   WHERE id = :id;
-- login válido:     UPDATE users SET failed_login_attempts = 0, locked_until = NULL WHERE id = :id;
COMMIT;
```

Nenhuma informação que permita inferir se o e-mail existe, se a conta está bloqueada,
se a senha estava correta ou qualquer outro estado interno é exposta ao cliente — a
resposta de falha de autenticação permanece genérica (`401`) em todos esses casos,
exceto quando a conta está em período de bloqueio, situação em que a API responde
`429` (também com mensagem genérica, sem detalhar tempo restante ou motivo específico
além de "muitas tentativas").

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*
*Reavaliado após a revisão de segurança desta atualização — ver coluna "Como o plano
atende" para os itens acrescentados.*

| Princípio | Avaliação | Como o plano atende |
|---|---|---|
| I. Segurança e Privacidade por Design | PASS | Argon2id para hashing de senha; hash nunca retornado ao frontend; sessão via cookie `__Host-inktrove_session` (prod) `HttpOnly`+`Secure`+`SameSite=Lax`; proteção CSRF (`Origin`/`Referer`) nas rotas mutáveis; token de sessão gerado com `secrets.token_urlsafe` e armazenado apenas como `SHA-256(token)` (nunca em texto puro); revogação imediata de sessão no logout (`revoked_at`); rate limiting transacional (`SELECT ... FOR UPDATE`); todas as rotas privadas exigem sessão válida verificada no backend (nunca apenas presença de cookie); validação de input via Pydantic; SQLAlchemy ORM (sem SQL concatenado); secrets via `.env` não versionado; stack traces nunca expostos; logs não registram senha, hash, token ou `token_hash`; princípio do menor privilégio no usuário do banco |
| II. Especificação Antes da Implementação | PASS | Plano deriva diretamente de `spec.md` aprovado; refinamentos de segurança desta revisão implementam os mesmos FR-001..FR-011, sem introduzir escopo novo |
| III. Separação de Responsabilidades | PASS | Next.js nunca acessa PostgreSQL diretamente; middleware do Next.js realiza apenas checagem de presença de cookie (navegação), nunca autenticação; toda regra de negócio (validação de credenciais, hashing, sessão, CSRF, rate limiting) vive no backend FastAPI; frontend consome apenas a API HTTP |
| IV. Qualidade e Consistência de Código | PASS | Backend com type hints + PEP 8 (ruff/black); frontend TypeScript strict, sem `any`, eslint/prettier |
| V. Integridade de Dados | PASS | PostgreSQL; migrations Alembic obrigatórias para `users`/`sessions`; `sessions.token_hash` `UNIQUE NOT NULL` com índice; FK `sessions.user_id → users.id` (`ON DELETE CASCADE`) com constraint no banco; índice único em `users.email` (normalizado); constraints `NOT NULL` em todos os campos obrigatórios de `users` e `sessions` (ver `data-model.md`) |
| VI. Disciplina de Testes | PASS | Testes de unidade para hashing/validação de credenciais/rate limiting/CSRF/geração e verificação de `token_hash`; testes de integração para os endpoints de auth cobrindo: sessão recém-criada, sessão dentro da janela de 2h, sessão expirada por inatividade, sessão renovada por atividade, sessão revogada, usuário inativo, atributos do cookie, CSRF (origem válida/ inválida/ausente), concorrência do rate limiting |
| VII. Simplicidade Incremental | PASS | Sessão server-side simples (uma tabela) em vez de JWT+blocklist; rate limiting via `SELECT ... FOR UPDATE` na própria tabela `users` (sem Redis/infra externa); CSRF via headers já disponíveis na requisição (sem token adicional/armazenamento extra); nenhum campo/rota antecipando fases futuras do roadmap |
| VIII. Contratos de API Explícitos e Previsíveis | PASS | Contratos definidos em `contracts/auth-api.yaml` (OpenAPI) com schemas Pydantic de request/response; erros em formato estruturado único; códigos HTTP corretos (`200`/`204`/`401`/`403`/`422`/`429`); endpoints nunca retornam modelos ORM, `password_hash`, token de sessão ou `token_hash` |

Nenhuma violação identificada. `Complexity Tracking` não é necessário. Nenhum conflito
entre as melhorias desta revisão e a constitution — todas as decisões (sessão
server-side, CSRF simples, cookie `__Host-`, hashing de token, rate limiting sem
infraestrutura externa) já eram compatíveis com os princípios existentes e apenas os
tornam explícitos e mais rigorosos.

## Project Structure

### Documentation (this feature)

```text
specs/001-auth-dashboard/
├── plan.md               # This file (/speckit-plan command output)
├── research.md           # Phase 0 output (/speckit-plan command)
├── data-model.md         # Phase 1 output (/speckit-plan command)
├── quickstart.md         # Phase 1 output (/speckit-plan command)
├── contracts/            # Phase 1 output (/speckit-plan command)
│   └── auth-api.yaml
└── tasks.md               # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── main.py                  # FastAPI app, middleware (CORS, error handler)
│   ├── config.py                # Settings via env vars (.env), incl. SESSION_COOKIE_*
│   ├── db/
│   │   ├── session.py           # Async engine/session factory
│   │   └── base.py              # Declarative base
│   ├── models/
│   │   ├── user.py              # SQLAlchemy model: users (incl. is_active)
│   │   └── session.py           # SQLAlchemy model: sessions (incl. token_hash, revoked_at)
│   ├── schemas/
│   │   ├── auth.py              # Pydantic request/response contracts
│   │   └── errors.py            # Formato estruturado único de erro
│   ├── services/
│   │   ├── auth_service.py      # Orquestra login/logout (usa os serviços abaixo)
│   │   ├── password_service.py  # Hash/verify Argon2id
│   │   ├── session_service.py   # Gera token, calcula SHA-256, cria/valida/revoga sessão (sliding expiration)
│   │   ├── rate_limit_service.py# Contagem de tentativas falhas / bloqueio, transacional (SELECT ... FOR UPDATE)
│   │   └── csrf_service.py      # Validação de Origin/Referer para rotas mutáveis
│   ├── api/
│   │   └── auth.py              # Rotas: /api/auth/login, /logout, /me
│   └── dependencies/
│       ├── current_user.py      # Dependency FastAPI que valida sessão via session_service (401 se inválida)
│       └── csrf.py               # Dependency FastAPI aplicada a POST /login e /logout (403 se inválido)
├── alembic/
│   └── versions/                # Migrations (users, sessions)
└── tests/
    ├── unit/
    │   ├── test_password_service.py
    │   ├── test_session_service.py       # geração/hash de token, sliding expiration, revogação
    │   ├── test_rate_limit_service.py    # inclui teste de concorrência/atomicidade
    │   └── test_csrf_service.py
    ├── integration/
    │   └── test_auth_api.py              # inclui cenários de cookie, sessão expirada/revogada, CSRF, 429
    └── contract/
        └── test_auth_contracts.py

frontend/
├── src/
│   ├── app/
│   │   ├── login/
│   │   │   └── page.tsx         # Tela de login (design system: tela de login)
│   │   ├── dashboard/
│   │   │   └── page.tsx         # Dashboard (server component, valida sessão via API — fonte de verdade)
│   │   └── layout.tsx
│   ├── middleware.ts             # Checagem PRELIMINAR de presença do cookie (navegação apenas,
│   │                              # nunca autoridade de autenticação — ver plan.md § Security Architecture)
│   ├── components/
│   │   ├── auth/LoginForm.tsx
│   │   └── dashboard/RoadmapCard.tsx  # Cards não-funcionais (Clientes, Tatuagens, ...)
│   ├── lib/
│   │   └── api-client.ts        # Client HTTP tipado para a API FastAPI
│   └── styles/
│       └── tokens.css            # Tokens do Design System (docs/design-system.md)
└── tests/
    └── unit/
        └── LoginForm.test.tsx

docker/
└── supervisord.conf              # Orquestra Next.js + FastAPI + PostgreSQL no container único
```

Os novos arquivos `session_service.py` e `csrf_service.py` (backend) formalizam
responsabilidades que já estavam implícitas no plano anterior (a sessão precisava ser
criada/validada em algum lugar; a proteção CSRF é um requisito novo desta revisão) —
nenhum arquivo foi adicionado por antecipação de funcionalidade futura.

**Structure Decision**: Web application com frontend e backend desacoplados (Opção 2),
conforme Princípio III da constitution (frontend Next.js nunca acessa o banco
diretamente **nem decide autenticação** — o `middleware.ts` do Next.js é estritamente
uma otimização de navegação client-side, e a única autoridade de autenticação é o
FastAPI validando a sessão contra o PostgreSQL a cada requisição). `backend/` contém a
API FastAPI organizada em camadas (models → services → api), com Alembic para
migrations (Princípio V). `frontend/` contém o Next.js App Router consumindo a API
apenas via `lib/api-client.ts`. Um diretório `docker/` na raiz guarda a configuração do
`supervisord` usada para rodar os três processos (Next.js, FastAPI, PostgreSQL) dentro
do container único definido na constitution.

## Complexity Tracking

*Nenhuma violação da Constitution Check — seção não aplicável.*
