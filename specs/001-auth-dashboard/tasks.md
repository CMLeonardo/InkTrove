---

description: "Task list template for feature implementation"
---

# Tasks: MVP - Login, Autenticação e Dashboard

**Input**: Design documents from `/specs/001-auth-dashboard/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/auth-api.yaml, quickstart.md

**Tests**: Incluídas. A constitution (Princípio VI — Disciplina de Testes, NON-NEGOTIABLE
via Princípio I para tudo que toca segurança) exige explicitamente testes unitários
para regras de negócio, testes de integração para APIs, e testes específicos de
autenticação (login, logout, proteção de rotas, hashing de senha) antes de a feature
ser considerada concluída.

**Organization**: Tarefas agrupadas por user story (spec.md) para permitir
implementação e teste independentes de cada uma.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Pode rodar em paralelo (arquivos diferentes, sem dependência de tarefas incompletas)
- **[Story]**: A qual user story a tarefa pertence (US1, US2, US3)
- Caminhos de arquivo exatos incluídos em cada descrição

## Path Conventions

Conforme `plan.md` § Project Structure (Web application, Opção 2):
- Backend: `backend/src/`, `backend/tests/`, `backend/alembic/`
- Frontend: `frontend/src/`, `frontend/tests/`
- Infra: `docker/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Inicialização dos projetos backend e frontend e da infraestrutura de container único.

- [X] T001 Criar a estrutura de diretórios do backend (`backend/src/{db,models,schemas,services,api,dependencies}`, `backend/tests/{unit,integration,contract}`, `backend/alembic`) conforme `plan.md` § Project Structure
- [X] T002 Criar a estrutura de diretórios do frontend (`frontend/src/{app/login,app/dashboard,components/auth,components/dashboard,lib,styles}`, `frontend/tests/unit`) conforme `plan.md` § Project Structure
- [X] T003 [P] Inicializar projeto Python do backend em `backend/pyproject.toml` com dependências: `fastapi`, `sqlalchemy[asyncio]`, `asyncpg`, `alembic`, `argon2-cffi`, `pydantic`, `pytest`, `pytest-asyncio`, `httpx`, `ruff`, `black` (Python 3.12, per `plan.md` Technical Context)
- [X] T004 [P] Inicializar projeto Next.js do frontend em `frontend/package.json` com `next`, `react`, `typescript`, `eslint`, `prettier`, `vitest`, `@testing-library/react` (Next.js 14+ App Router, React 18, TypeScript 5.x)
- [X] T005 [P] Configurar `ruff`/`black` do backend em `backend/pyproject.toml` (PEP 8 + type hints obrigatórios — Princípio IV)
- [X] T006 [P] Configurar `eslint`/`prettier` do frontend em `frontend/.eslintrc.json` e `frontend/.prettierrc`
- [X] T007 Configurar `frontend/tsconfig.json` em modo `strict: true` (proibir `any` — Princípio IV)
- [X] T008 [P] Criar `backend/src/config.py` com classe `Settings` (pydantic-settings) carregando: `DATABASE_URL`, `SESSION_COOKIE_NAME`, `SESSION_COOKIE_SECURE`, `SESSION_COOKIE_SAMESITE`, `SESSION_TTL_MINUTES`, `LOGIN_MAX_ATTEMPTS`, `LOGIN_LOCKOUT_MINUTES`, `FRONTEND_ORIGIN` — nenhum valor hardcoded (`plan.md` § Cookie de sessão)
- [X] T009 Criar `.env.example` na raiz documentando todas as variáveis de T008 (sem valores reais/secrets) e confirmar que `.env` consta em `.gitignore` (Princípio I)
- [X] T010 [P] Criar `docker/Dockerfile` e `docker/supervisord.conf` orquestrando Next.js + FastAPI + PostgreSQL em container único, com volume Docker para dados do Postgres (`plan.md` Target Platform; constitution § Stack Tecnológica)
- [X] T011 Configurar scaffolding do Alembic em `backend/alembic/env.py` apontando para a metadata de `backend/src/db/base.py` e para `DATABASE_URL` de `backend/src/config.py`

**Checkpoint**: Projetos backend e frontend inicializados; nenhuma lógica de negócio ainda.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Schema de banco, serviços de segurança e infraestrutura de API/rota que TODAS as user stories exigem para sequer serem testáveis (login precisa de `users`+`sessions`; dashboard e logout dependem de sessão já existente).

**⚠️ CRITICAL**: Nenhuma user story pode começar antes desta fase estar completa.

- [X] T012 Criar `backend/src/db/base.py` (Declarative Base) e `backend/src/db/session.py` (engine assíncrono `asyncpg` + factory de sessão SQLAlchemy 2.x) usando `Settings.DATABASE_URL`
- [X] T013 [P] Criar model `User` em `backend/src/models/user.py` com os campos de `data-model.md` § `users`: `id` (UUID, PK, default `gen_random_uuid()`), `email` (único, `NOT NULL`, normalizado/lowercase — índice único em `lower(email)` ou `citext`), `password_hash` (`NOT NULL`), `is_active` (`NOT NULL`, default `true`), `failed_login_attempts` (`NOT NULL`, default `0`), `locked_until` (nullable), `created_at` (`NOT NULL`, default `now()`), `updated_at` (`NOT NULL`, default `now()`)
- [X] T014 [P] Criar model `Session` em `backend/src/models/session.py` com os campos de `data-model.md` § `sessions`: `id` (UUID, PK), `user_id` (`NOT NULL`, FK `users.id` `ON DELETE CASCADE`), `token_hash` (`varchar(64)`, `UNIQUE NOT NULL`, indexado), `created_at` (`NOT NULL`, default `now()`), `last_activity_at` (`NOT NULL`, default `now()`), `expires_at` (`NOT NULL`, default `now() + interval '2 hours'`), `revoked_at` (nullable); índices adicionais em `user_id` e `expires_at`
- [X] T015 Gerar migration Alembic em `backend/alembic/versions/` criando as tabelas `users` e `sessions` com todas as constraints e índices de T013/T014 (depende de T013, T014)
- [X] T016 [P] Criar `backend/src/schemas/errors.py` com `ErrorResponse` (`detail: str`, obrigatório) — formato estruturado único de erro, sem stack traces (Princípio VIII; `contracts/auth-api.yaml`)
- [X] T017 [P] Criar `backend/src/schemas/auth.py` com `LoginRequest` (`email: EmailStr`, `password: str`, `minLength=1`) e `UserResponse` (`id: UUID`, `email: EmailStr` — nunca `password_hash`, token ou `token_hash`) conforme `contracts/auth-api.yaml`
- [X] T018 Implementar esqueleto do FastAPI em `backend/src/main.py`: CORS restrito a `FRONTEND_ORIGIN` (sem `*`), exception handler global retornando `ErrorResponse` sem stack trace/detalhe interno (SC-003)
- [X] T019 [P] Implementar `backend/src/services/password_service.py`: `hash_password`/`verify_password` com Argon2id (`argon2-cffi`) — nunca texto puro (FR-003)
- [X] T020 [P] Implementar `backend/src/services/session_service.py`: `generate_token` (`secrets.token_urlsafe(32)`), `hash_token` (SHA-256 hex), `create_session`, `validate_session` (condição completa de `data-model.md`: sessão existe AND `revoked_at IS NULL` AND `now() < expires_at` AND usuário existe AND `is_active = true`), `touch_session` (sliding expiration: `last_activity_at = now()`, `expires_at = now() + 2h` em um único `UPDATE`), `revoke_session` (`revoked_at = now()`) — nunca persiste o token em texto puro, apenas `token_hash`
- [X] T021 [P] Implementar `backend/src/services/rate_limit_service.py`: tentativa falha incrementa `failed_login_attempts`; ao atingir 5, define `locked_until = now() + 10min`; login bem-sucedido reseta `failed_login_attempts = 0` e `locked_until = NULL`; toda leitura+escrita dentro de uma transação com `SELECT ... FOR UPDATE` na linha do usuário (`plan.md` § Rate limiting transacional — evita condição de corrida)
- [X] T022 [P] Implementar `backend/src/services/csrf_service.py`: valida header `Origin` (fallback `Referer`) contra `FRONTEND_ORIGIN`; ausência ou divergência levanta exceção (fail-closed) — sem token adicional nem armazenamento extra (`plan.md` § Proteção CSRF)
- [X] T023 Implementar `backend/src/dependencies/current_user.py`: extrai o cookie `SESSION_COOKIE_NAME`, calcula `SHA-256`, chama `session_service.validate_session`; levanta `HTTPException(401)` se inválida; em caso de sucesso, chama `touch_session` (sliding expiration)
- [X] T024 [P] Implementar `backend/src/dependencies/csrf.py`: dependency que chama `csrf_service`, levantando `HTTPException(403)` em caso de falha — aplicável apenas às rotas mutáveis (`POST`/`PUT`/`PATCH`/`DELETE`)
- [X] T025 [P] Criar `frontend/src/lib/api-client.ts`: client HTTP tipado para `/api/auth/login`, `/api/auth/logout`, `/api/auth/me`, sempre com `credentials: 'include'` e `cache: 'no-store'` nas chamadas de sessão
- [X] T026 [P] Implementar `frontend/src/middleware.ts`: verifica **apenas a presença** do cookie `SESSION_COOKIE_NAME` nas rotas privadas (`/dashboard`) e redireciona para `/login` quando ausente — comentário explícito de que isso NÃO é autenticação (`plan.md` § Autoridade de autenticação); autorização real sempre no FastAPI
- [X] T027 [P] Criar `frontend/src/styles/tokens.css` com as CSS custom properties de `docs/design-system.md` § 23 (cores, radius, espaçamento)
- [X] T028 Configurar `frontend/src/app/layout.tsx` (fontes Inter + DM Serif Display, fundo `--color-background`, import de `tokens.css`) (depende de T027)

**Checkpoint**: Schema de banco, serviços de segurança (senha, sessão, rate limiting, CSRF) e esqueleto de API/frontend prontos — as user stories podem começar.

---

## Phase 3: User Story 1 - Login com e-mail e senha (Priority: P1) 🎯 MVP

**Goal**: Permitir que o tatuador entre com e-mail/senha e acesse a área privada; credenciais
inválidas são recusadas com mensagem genérica; acesso direto ao dashboard sem sessão é
bloqueado (FR-001, FR-002, FR-003, FR-006, FR-007, FR-011).

**Independent Test**: Inserir usuário no banco (via `quickstart.md` § Setup), acessar
`/login`, autenticar com credenciais válidas → chegar ao `/dashboard`; repetir com
credenciais inválidas → erro genérico; acessar `/dashboard` diretamente sem sessão →
redirect para `/login`.

### Tests for User Story 1 ⚠️

> **NOTE: Escrever estes testes PRIMEIRO, confirmar que falham antes de implementar**

- [X] T029 [P] [US1] Teste unitário de `password_service` em `backend/tests/unit/test_password_service.py`: hash produz saída diferente a cada chamada (salt), `verify_password` aceita a senha correta e rejeita a incorreta
- [X] T030 [P] [US1] Teste unitário de `session_service` em `backend/tests/unit/test_session_service.py`: token gerado tem entropia/unicidade adequada, `hash_token` é determinístico (SHA-256), `create_session` persiste apenas `token_hash` (nunca o token em texto puro), `validate_session` aplica a condição completa de `data-model.md` (existe AND não revogada AND não expirada AND usuário ativo)
- [X] T031 [P] [US1] Teste unitário de `rate_limit_service` em `backend/tests/unit/test_rate_limit_service.py`, incluindo caso de **concorrência**: duas tentativas falhas simuladas concorrentes para a mesma conta resultam em `failed_login_attempts` corretamente incrementado (sem subcontagem — valida o `SELECT ... FOR UPDATE`); 5ª falha define `locked_until = now() + 10min`; sucesso reseta ambos os campos
- [X] T032 [P] [US1] Teste unitário de `csrf_service` em `backend/tests/unit/test_csrf_service.py`: `Origin` válido aceito, `Origin` inválido rejeitado, ausência de `Origin` cai para `Referer`, ausência de ambos rejeitada
- [X] T033 [P] [US1] Teste de contrato de `POST /api/auth/login` em `backend/tests/contract/test_auth_contracts.py` validando os schemas de `contracts/auth-api.yaml` (`200` → `UserResponse` sem `password_hash`/token; `401`/`403`/`422`/`429` → `ErrorResponse`)
- [X] T034 [US1] Teste de integração em `backend/tests/integration/test_auth_api.py`: `POST /api/auth/login` com credenciais válidas → `200` + header `Set-Cookie` com nome/atributos de `Settings` (Acceptance Scenario 1)
- [X] T035 [US1] Teste de integração em `backend/tests/integration/test_auth_api.py`: credenciais inválidas → `401` com mensagem genérica, sem revelar se o e-mail existe (Acceptance Scenario 2; FR-007)
- [X] T036 [US1] Teste de integração em `backend/tests/integration/test_auth_api.py`: 6ª tentativa consecutiva falha (mesmo com senha correta) → `429`; após `LOGIN_LOCKOUT_MINUTES` (mock de relógio) → tentativa aceita novamente (FR-011; SC-006)
- [X] T037 [US1] Teste de integração em `backend/tests/integration/test_auth_api.py`: `POST /api/auth/login` com header `Origin` divergente de `FRONTEND_ORIGIN` → `403` (proteção CSRF)
- [X] T038 [US1] Teste de integração em `backend/tests/integration/test_auth_api.py`: acesso direto a rota privada (`GET /api/auth/me`) sem cookie de sessão → `401` (Acceptance Scenario 3; FR-006)

### Implementation for User Story 1

- [X] T039 [US1] Implementar `auth_service.login()` em `backend/src/services/auth_service.py`: orquestra `rate_limit_service` (checa/atualiza bloqueio), `password_service.verify_password`, `session_service.create_session`; retorna `UserResponse` — nunca expõe `password_hash` ou token (depende de T019–T021)
- [X] T040 [US1] Implementar rota `POST /api/auth/login` em `backend/src/api/auth.py`, com a dependency de CSRF (T024) aplicada, chamando `auth_service.login`; em sucesso, define `Set-Cookie` com `SESSION_COOKIE_NAME`/`SESSION_COOKIE_SECURE`/`SESSION_COOKIE_SAMESITE` de `Settings`, `HttpOnly`, `Path=/`, `Max-Age=SESSION_TTL_MINUTES*60` (depende de T039)
- [X] T041 [US1] Registrar o router de `backend/src/api/auth.py` em `backend/src/main.py` sob o prefixo `/api` (depende de T040)
- [X] T042 [P] [US1] Implementar `LoginForm` em `frontend/src/components/auth/LoginForm.tsx` (campos e-mail/senha per `docs/design-system.md` § 18), chamando `api-client.login`, redirecionando para `/dashboard` em sucesso, exibindo mensagem de erro genérica em falha
- [X] T043 [US1] Implementar `frontend/src/app/login/page.tsx` usando `LoginForm`, layout centralizado com logo/tokens do Design System (`docs/design-system.md` § 18) (depende de T042)
- [X] T044 [US1] Em `frontend/src/app/login/page.tsx`, adicionar checagem server-side via `GET /api/auth/me`: se `200`, redirecionar para `/dashboard` sem pedir credenciais novamente (Edge Case — acessar `/login` já autenticado) (depende de T043)

**Checkpoint**: User Story 1 completa e testável de forma independente (login, credenciais inválidas, rate limiting, CSRF, proteção de rota).

---

## Phase 4: User Story 2 - Acesso ao Dashboard autenticado (Priority: P2)

**Goal**: Após login, exibir dashboard confirmando a sessão ativa com cards não-funcionais
das fases futuras do roadmap; sessão expirada/inválida nega acesso na próxima verificação
(FR-008, FR-009, FR-010).

**Independent Test**: Fazer login, verificar que `/dashboard` exibe saudação + 6 cards
não-funcionais (Clientes, Tatuagens, Galeria, Financeiro, Estoque, Aftercare); invalidar a
sessão diretamente no banco e confirmar que uma nova interação é negada.

### Tests for User Story 2 ⚠️

- [X] T045 [P] [US2] Teste de contrato de `GET /api/auth/me` em `backend/tests/contract/test_auth_contracts.py` (`200` → `UserResponse`; `401` → `ErrorResponse`)
- [X] T046 [US2] Teste de integração em `backend/tests/integration/test_auth_api.py`: `GET /api/auth/me` com sessão válida → `200`, e confirma que `last_activity_at`/`expires_at` foram renovados (sliding expiration)
- [X] T047 [US2] Teste de integração em `backend/tests/integration/test_auth_api.py`: sessão expirada por inatividade (`last_activity_at` manipulado para >2h atrás) → `401` (Acceptance Scenario 2 de US2; FR-010)
- [X] T048 [US2] Teste de integração em `backend/tests/integration/test_auth_api.py`: usuário com `is_active = false` → `401` mesmo com sessão presente (edge case de usuário desativado)

### Implementation for User Story 2

- [X] T049 [US2] Implementar rota `GET /api/auth/me` em `backend/src/api/auth.py` usando a dependency `current_user` (T023), retornando `UserResponse` (depende de T023, T041)
- [X] T050 [P] [US2] Implementar `RoadmapCard` em `frontend/src/components/dashboard/RoadmapCard.tsx` (card não-funcional per `docs/design-system.md` § 16 — apenas título/label, sem ação real)
- [X] T051 [US2] Implementar `frontend/src/app/dashboard/page.tsx` (Server Component): chama `GET /api/auth/me`; em `401`, redireciona para `/login`; em `200`, renderiza saudação + 6 `RoadmapCard` (Clientes, Tatuagens, Galeria, Financeiro, Estoque, Aftercare) per FR-008 (depende de T049, T050)
- [X] T052 [US2] Estender o `matcher` de `frontend/src/middleware.ts` para cobrir `/dashboard` (checagem preliminar de presença de cookie, per T026)

**Checkpoint**: User Stories 1 e 2 funcionam de forma independente.

---

## Phase 5: User Story 3 - Logout (Priority: P3)

**Goal**: Permitir encerrar a sessão explicitamente; sessão revogada nega acesso imediato a
rotas privadas, mesmo via botão "voltar" do navegador (FR-005).

**Independent Test**: Login → acionar logout → confirmar redirecionamento para `/login` e
que uma nova tentativa de acessar `/dashboard` (inclusive via "voltar") é negada.

### Tests for User Story 3 ⚠️

- [X] T053 [P] [US3] Teste de contrato de `POST /api/auth/logout` em `backend/tests/contract/test_auth_contracts.py` (`204` sem corpo; `401`/`403` → `ErrorResponse`)
- [X] T054 [US3] Teste de integração em `backend/tests/integration/test_auth_api.py`: `POST /api/auth/logout` com sessão válida → `204`, `sessions.revoked_at` preenchido, `Set-Cookie` limpa o cookie (`Max-Age=0`) (Acceptance Scenario 1)
- [X] T055 [US3] Teste de integração em `backend/tests/integration/test_auth_api.py`: `GET /api/auth/me` após logout → `401` (sessão revogada, independente de `expires_at`) (Acceptance Scenario 2)
- [X] T056 [US3] Teste de integração em `backend/tests/integration/test_auth_api.py`: `POST /api/auth/logout` com `Origin` divergente → `403` (proteção CSRF)

### Implementation for User Story 3

- [X] T057 [US3] Implementar `auth_service.logout()` em `backend/src/services/auth_service.py`, chamando `session_service.revoke_session` (`revoked_at = now()`) (depende de T020, T039)
- [X] T058 [US3] Implementar rota `POST /api/auth/logout` em `backend/src/api/auth.py`, com dependencies de CSRF (T024) e `current_user` (T023), chamando `auth_service.logout` e respondendo `204` com `Set-Cookie` limpando o cookie (mesmos atributos, `Max-Age=0`) (depende de T057)
- [X] T059 [P] [US3] Implementar ação de logout em `frontend/src/lib/api-client.ts` (função `logout()`) chamando `POST /api/auth/logout` e redirecionando para `/login` em sucesso
- [X] T060 [US3] Adicionar controle "Sair" em `frontend/src/app/dashboard/page.tsx` (ou componente de header do dashboard) chamando `api-client.logout()` (depende de T051, T059)
- [X] T061 [US3] Confirmar em `frontend/src/lib/api-client.ts` que a chamada a `GET /api/auth/me` usa `cache: 'no-store'`, garantindo que o botão "voltar" do navegador após logout force nova verificação server-side (Acceptance Scenario 2 de US3)

**Checkpoint**: Todas as três user stories funcionam de forma independente.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Qualidade, segurança e validação final que atravessam todas as user stories.

- [X] T062 [P] Teste unitário de `LoginForm` em `frontend/tests/unit/LoginForm.test.tsx` (renderiza campos, submete, exibe erro genérico em falha)
- [X] T063 Revisar `backend/src/main.py` e todos os `services/` para confirmar que nenhum log registra senha, hash de senha, token de sessão ou `token_hash` (Princípio I)
- [X] T064 Rodar `ruff`/`black` no backend e `eslint`/`prettier` no frontend; corrigir violações (Princípio IV)
- [ ] T065 Executar a validação de `specs/001-auth-dashboard/quickstart.md` de ponta a ponta (cenários manuais + suíte automatizada `pytest`/`vitest`) — **parcial**: `pytest` (12 passed, 30 skipped por ausência de PostgreSQL/Docker neste ambiente) e `vitest` (4 passed) já rodam limpos; os cenários manuais e os testes de integração/contrato que dependem de banco exigem subir o container (`docker/Dockerfile`) e rodar a migration antes de poderem ser validados de fato
- [X] T066 [P] Checklist de hardening de segurança: confirmar atributos do cookie (`__Host-` em config de produção), allowlist de CORS, ausência de secrets versionados, `.env.example` completo (`plan.md` § Security Architecture)
- [X] T067 Revisar `frontend/src/app/login/page.tsx` e `frontend/src/app/dashboard/page.tsx` para confirmar uso exclusivo dos tokens de `docs/design-system.md` (sem cores/valores ad-hoc)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: sem dependências — pode começar imediatamente
- **Foundational (Phase 2)**: depende da conclusão do Setup — BLOQUEIA todas as user stories
- **User Stories (Phase 3–5)**: todas dependem da conclusão do Foundational
  - Podem prosseguir em paralelo (se houver equipe) ou sequencialmente em ordem de prioridade (P1 → P2 → P3)
  - US2 e US3 reaproveitam a rota `/api/auth/*` e o arquivo `backend/src/api/auth.py` criados em US1 — na prática, US1 deve ser implementada primeiro mesmo que "independentemente testável" signifique que cada uma tem seu próprio conjunto de cenários de aceitação verificáveis isoladamente após existir
- **Polish (Phase 6)**: depende de todas as user stories desejadas estarem completas

### User Story Dependencies

- **User Story 1 (P1)**: pode começar após o Foundational (Phase 2) — sem dependência de outras stories
- **User Story 2 (P2)**: pode começar após o Foundational; reutiliza `backend/src/api/auth.py` (criado em US1) para adicionar `GET /api/auth/me` — se US1 ainda não foi implementada, T049 também cria o arquivo
- **User Story 3 (P3)**: pode começar após o Foundational; reutiliza `backend/src/services/auth_service.py` e `backend/src/api/auth.py` (criados em US1)

### Within Each User Story

- Testes escritos e falhando ANTES da implementação
- Models (Foundational) antes de services
- Services antes de endpoints
- Implementação core antes de integração frontend

### Parallel Opportunities

- Todas as tarefas `[P]` do Setup podem rodar em paralelo
- Todas as tarefas `[P]` do Foundational podem rodar em paralelo (T013/T014; T016/T017; T019/T020/T021/T022; T023/T024; T025/T026/T027)
- Testes unitários/contrato `[P]` de cada story podem rodar em paralelo entre si (arquivos distintos); testes de integração da mesma story compartilham `test_auth_api.py` e não são paralelos entre si
- Componentes de frontend `[P]` (ex.: `LoginForm.tsx`, `RoadmapCard.tsx`) são independentes dos arquivos de backend

---

## Parallel Example: User Story 1

```bash
# Testes unitários e de contrato de US1 podem ser disparados juntos:
Task: "Unit test password_service em backend/tests/unit/test_password_service.py"
Task: "Unit test session_service em backend/tests/unit/test_session_service.py"
Task: "Unit test rate_limit_service (incl. concorrência) em backend/tests/unit/test_rate_limit_service.py"
Task: "Unit test csrf_service em backend/tests/unit/test_csrf_service.py"
Task: "Contract test POST /api/auth/login em backend/tests/contract/test_auth_contracts.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 apenas)

1. Completar Phase 1: Setup
2. Completar Phase 2: Foundational (CRÍTICO — bloqueia todas as stories)
3. Completar Phase 3: User Story 1 (Login)
4. **PARAR e VALIDAR**: testar US1 de forma independente via `quickstart.md`
5. Demonstrar/avaliar antes de prosseguir

### Incremental Delivery

1. Setup + Foundational → fundação pronta
2. US1 (Login) → testar independentemente → MVP demonstrável
3. US2 (Dashboard) → testar independentemente → incremento
4. US3 (Logout) → testar independentemente → feature completa
5. Cada story agrega valor sem quebrar as anteriores

---

## Notes

- `[P]` = arquivos diferentes, sem dependência de tarefa incompleta
- `[Story]` mapeia a tarefa à user story correspondente para rastreabilidade
- Confirmar que os testes falham antes de implementar (TDD, per constitution Princípio VI)
- Fazer commit após cada tarefa ou grupo lógico de tarefas
- Parar em qualquer checkpoint para validar a story isoladamente
- Nenhuma tarefa desta lista antecipa funcionalidade de fases futuras do roadmap (Clientes, Tatuagens, Galeria, Financeiro, Estoque, Aftercare) — Princípio VII
