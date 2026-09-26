---

description: "Task list for Fase 02 - Gestão de Clientes"
---

# Tasks: Fase 02 - Gestão de Clientes

**Input**: Design documents from `/specs/002-gestao-clientes/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/clients-api.yaml, quickstart.md

**Tests**: INCLUÍDOS — a constitution (Princípio VI) exige testes unitários para regras de negócio e testes de integração para APIs, e o `plan.md` lista explicitamente `test_client_service.py`, `test_clients_api.py`, `test_clients_contracts.py` e `ClientForm.test.tsx`.

**Organization**: Tasks agrupadas por user story para permitir implementação e teste independentes de cada história.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Pode rodar em paralelo (arquivos diferentes, sem dependências pendentes)
- **[Story]**: User story à qual a task pertence (US1..US6)
- Todos os caminhos são relativos à raiz do repositório (Web app: `backend/`, `frontend/`)

## Convenções herdadas da Fase 01 (ler antes de começar)

- Autenticação: `get_current_user` em `backend/src/dependencies/current_user.py` — usar em TODAS as rotas de clientes (FR-015).
- CSRF: `verify_csrf` em `backend/src/dependencies/csrf.py` — usar em TODAS as rotas mutáveis (`POST`, `PATCH`, `PUT`).
- Erros: `ErrorResponse` em `backend/src/schemas/errors.py`; o handler global de `HTTPException` em `backend/src/main.py` faz `str(exc.detail)` — portanto erros simples (404) devem usar `HTTPException(detail="...")`, mas o `409` de duplicidade (que carrega `possible_duplicates`) DEVE ser retornado como `JSONResponse` explícito com `DuplicateWarningResponse`, nunca via `HTTPException`.
- Validação `422`: não há handler customizado de `RequestValidationError`; manter o comportamento padrão do FastAPI já usado na Fase 01 (`backend/tests/contract/test_auth_contracts.py`) — não criar handler novo nesta feature.
- Dados de anamnese/consentimento são sensíveis: NUNCA logar conteúdo de request/response dessas rotas (Princípio I).
- Nenhuma dependência nova: `pydantic[email]` (para `EmailStr`) já está em `backend/pyproject.toml`.
- Nenhum endpoint `DELETE` de cliente (FR-009, spec § Fora de Escopo).

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirmar a base da Fase 01 — nenhuma infraestrutura ou dependência nova é introduzida (research.md item 9).

- [ ] T001 Validar baseline da Fase 01 antes de qualquer mudança: rodar `pytest tests/unit tests/integration tests/contract -v` em `backend/` e `npm run test` em `frontend/`, confirmando que tudo passa (sem alterar arquivos)
- [ ] T002 [P] Adicionar fixture `auth_client` em `backend/tests/conftest.py` que reaproveita as fixtures `client` e `test_user` existentes e faz `POST /api/auth/login` (email `tatuador@inktrove.local`, senha `Senha-Forte-123`) para devolver um `AsyncClient` com cookie de sessão válido e header `origin` já configurado (CSRF)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Modelos, migration, schemas base, esqueleto de serviço/router e proteção de rota no frontend — compartilhados por TODAS as user stories.

**⚠️ CRITICAL**: Nenhuma user story pode começar antes desta fase estar completa.

### Modelos e migration

- [ ] T003 [P] Criar model SQLAlchemy `Client` (tabela `clients`) em `backend/src/models/client.py`, seguindo o padrão de `backend/src/models/user.py`: `id` UUID PK default `gen_random_uuid()`; `full_name` `varchar` `NOT NULL`; `social_name`, `phone`, `whatsapp`, `email`, `address`, `city` `varchar` nullable; `birth_date` `date` nullable; `state` `varchar(2)` nullable; `general_notes` `text` nullable; `is_active` `boolean` `NOT NULL`, default `true`; `created_at` e `updated_at` `timestamptz` `NOT NULL`, default `now()` (`updated_at` com `onupdate`); relationships `anamnesis` e `consent` (`uselist=False`); índices `btree` em `is_active`, `full_name`, `phone`, `whatsapp`, `email`; NENHUMA constraint `UNIQUE` sobre `full_name`, `phone`, `whatsapp` ou `email` (FR-024)
- [ ] T004 [P] Criar model `ClientAnamnesis` (tabela `client_anamnesis`) em `backend/src/models/client_anamnesis.py`: `id` UUID PK default `gen_random_uuid()`; `client_id` UUID `UNIQUE NOT NULL`, FK → `clients.id` `ON DELETE CASCADE`; `allergies`, `skin_notes`, `healing_notes`, `medications`, `other_notes` `text` nullable; `created_at`/`updated_at` `timestamptz` `NOT NULL`, default `now()`
- [ ] T005 [P] Criar enum Python `ConsentStatus` (`pendente`, `aceito`, `recusado`, `revogado`) e model `ClientConsent` (tabela `client_consents`) em `backend/src/models/client_consent.py`: `id` UUID PK default `gen_random_uuid()`; `client_id` UUID `UNIQUE NOT NULL`, FK → `clients.id` `ON DELETE CASCADE`; `status` enum nativo PostgreSQL `client_consent_status` (`pendente`, `aceito`, `recusado`, `revogado`) `NOT NULL`, default `pendente`; `consented_at` `timestamptz` nullable; `term_version` `varchar` nullable; `note` `text` nullable; `created_at`/`updated_at` `timestamptz` `NOT NULL`, default `now()` (toda atualização/upsert avança `updated_at`)
- [ ] T006 Registrar `Client`, `ClientAnamnesis`, `ClientConsent` em `backend/src/models/__init__.py` (adicionar imports e entradas em `__all__`) para que o Alembic `env.py` os enxergue (depende de T003–T005)
- [ ] T007 Criar migration `backend/alembic/versions/0002_create_clients_tables.py` (`down_revision` = revisão de `0001_create_users_and_sessions.py`) criando o tipo enum `client_consent_status`, as tabelas `clients`, `client_anamnesis`, `client_consents` exatamente com as colunas/constraints de T003–T005 e os índices `btree` em `clients.is_active`, `clients.full_name`, `clients.phone`, `clients.whatsapp`, `clients.email`; `downgrade()` remove tabelas, índices e o tipo enum; validar com `alembic upgrade head` e `alembic downgrade -1` (depende de T006)

### Schemas base (compartilhados)

- [ ] T008 Criar `backend/src/schemas/client.py` com os schemas de saída e validadores reutilizáveis: `AnamnesisResponse` (`allergies`, `skin_notes`, `healing_notes`, `medications`, `other_notes` nullable + `updated_at`), `ConsentResponse` (`status` enum `pendente|aceito|recusado|revogado`, `consented_at`, `term_version`, `note` nullable + `updated_at`), `ClientListItem` (`id`, `full_name`, `phone`, `whatsapp`, `email`, `is_active`, `created_at`), `ClientDetailResponse` (todos os campos de `clients` + `anamnesis: AnamnesisResponse | None` + `consent: ConsentResponse | None`), todos com `model_config = ConfigDict(from_attributes=True)`; e funções validadoras reutilizáveis: `full_name` obrigatório com `strip()` e rejeição de vazio/apenas espaços (FR-001), `email` via `EmailStr` quando informado, `state` "2 letras maiúsculas correspondentes a uma UF brasileira válida" (lista fixa das 27 UFs; normalizar para maiúsculas), `birth_date` "data válida, não futura", strings opcionais vazias normalizadas para `None`, limites de tamanho razoáveis nos campos textuais (depende de T005 para o enum)

### Serviço e router base

- [ ] T009 Criar `backend/src/services/client_service.py` com a base compartilhada: exceção `ClientNotFoundError`; `async def get_client(db, client_id) -> Client` que carrega `anamnesis` e `consent` via `selectinload` e levanta `ClientNotFoundError` se inexistente (FR-022); sem nenhuma lógica de interpretação de anamnese (FR-011) e sem logar dados do cliente (depende de T006)
- [ ] T010 Criar `backend/src/api/clients.py` com `router = APIRouter(prefix="/clients", tags=["clients"], dependencies=[Depends(get_current_user)])`, helper interno que converte `ClientNotFoundError` em `HTTPException(404, detail="Cliente não encontrado.")` sem detalhes internos, e registrar `app.include_router(clients_router, prefix="/api")` em `backend/src/main.py` (depende de T008, T009)

### Frontend base

- [ ] T011 [P] Estender `frontend/src/middleware.ts`: adicionar `'/clientes'` em `PROTECTED_PATHS` e `'/clientes/:path*'` em `config.matcher` (FR-015 — redirecionamento para `/login` sem cookie)
- [ ] T012 [P] Adicionar em `frontend/src/lib/api-client.ts` os tipos TypeScript espelhando os schemas Pydantic (sem `any`): `ConsentStatus` (`'pendente' | 'aceito' | 'recusado' | 'revogado'`), `Anamnesis`, `Consent`, `ClientListItem`, `ClientListPage`, `ClientDetail`, `ClientCreatePayload`, `ClientUpdatePayload`, `DuplicateWarning` (`detail` + `possible_duplicates: ClientListItem[]`), e um helper interno de requisição JSON autenticada (`credentials: 'include'`) reaproveitando `ApiError`/`parseErrorDetail` existentes
- [ ] T013 [P] Criar `frontend/src/components/clients/ClientStatusBadge.tsx` exibindo "Ativo"/"Inativo" a partir de `isActive: boolean`, usando os tokens de `frontend/src/styles/tokens.css` (mesmo estilo inline de `RoadmapCard.tsx`)

**Checkpoint**: Migration aplicada, router `/api/clients` registrado (retornando 401 sem sessão), rota `/clientes` protegida no frontend — user stories podem começar.

---

## Phase 3: User Story 1 - Cadastro de novo cliente (Priority: P1) 🎯 MVP

**Goal**: Cadastrar um cliente informando ao menos o nome completo, com alerta não bloqueante de possível duplicidade (FR-001, FR-002, FR-021, FR-023, FR-024).

**Independent Test**: Login → `/clientes/novo` → informar apenas o nome completo → cliente criado com `is_active=true` e `created_at` preenchido; cadastrar outro com o mesmo nome → alerta de duplicidade → confirmar → segundo cliente criado (quickstart.md § US1).

### Tests for User Story 1 ⚠️

> Escrever primeiro e garantir que FALHAM antes da implementação.

- [ ] T014 [P] [US1] Testes unitários de duplicidade em `backend/tests/unit/test_client_service.py`: `find_possible_duplicates` casa `full_name` por `lower(trim(...))`, `email` por `lower(trim(...))`, `phone`/`whatsapp` apenas pelos dígitos (ex.: `(11) 98888-7777` casa `11988887777`); casa também clientes inativos; NÃO casa correspondência parcial; dois clientes com mesmo `full_name` mas contatos diferentes disparam alerta apenas pelo nome; campos ausentes/`None` nunca geram match
- [ ] T015 [P] [US1] Testes de contrato em `backend/tests/contract/test_clients_contracts.py` para `POST /api/clients`: `201` com shape de `ClientDetailResponse` (`anamnesis`/`consent` nulos, `is_active=true`); `409` com shape `DuplicateWarningResponse` (`detail` string + `possible_duplicates` lista de `ClientListItem`); `422` para `full_name` ausente/em branco, `email` malformado, `state` inválido (`"XX"`, `"s"`), `birth_date` futura
- [ ] T016 [P] [US1] Testes de integração em `backend/tests/integration/test_clients_api.py` para `POST /api/clients` usando `auth_client`: criação apenas com `full_name`; `401` sem sessão; `403` sem/ com `origin` inválido (CSRF); `409` sem criar registro quando `full_name`/`phone`/`whatsapp`/`email` coincide; reenvio com `confirm_duplicate: true` retorna `201` e cria registro independente; nenhum dado parcial salvo em caso de `422`

### Implementation for User Story 1

- [ ] T017 [US1] Adicionar a `backend/src/schemas/client.py` o `ClientCreateRequest` (`full_name` obrigatório `minLength: 1`; `social_name`, `birth_date`, `phone`, `whatsapp`, `email`, `address`, `city`, `state` (`minLength: 2`, `maxLength: 2`), `general_notes` opcionais/nullable; `confirm_duplicate: bool = False`) reutilizando os validadores de T008, e `DuplicateWarningResponse` (`detail: str`, `possible_duplicates: list[ClientListItem]`)
- [ ] T018 [US1] Implementar em `backend/src/services/client_service.py`: `find_possible_duplicates(db, data) -> list[Client]` (comparação EXATA após normalização conforme research.md item 2, contra clientes ativos E inativos, `OR` entre os campos informados, via ORM — sem SQL concatenado; normalização de dígitos de telefone via `func.regexp_replace(col, '\D', '', 'g')`) e `create_client(db, data) -> Client` que, quando `confirm_duplicate` é falso e há duplicados, levanta `PossibleDuplicateError(duplicates)` sem gravar nada; caso contrário cria com `is_active=True` e retorna o cliente recarregado com `anamnesis`/`consent` (depende de T017)
- [ ] T019 [US1] Implementar `POST /api/clients` em `backend/src/api/clients.py` com `dependencies=[Depends(verify_csrf)]`, `status_code=201`, `response_model=ClientDetailResponse`; capturar `PossibleDuplicateError` e retornar `JSONResponse(status_code=409, content=DuplicateWarningResponse(detail="Possível cliente duplicado encontrado.", possible_duplicates=[...]).model_dump(mode="json"))` — nunca via `HTTPException` (depende de T018)
- [ ] T020 [P] [US1] Adicionar `createClient(payload: ClientCreatePayload): Promise<ClientDetail>` em `frontend/src/lib/api-client.ts`, lançando um erro tipado `DuplicateClientError` (com `possibleDuplicates: ClientListItem[]`) quando a resposta for `409`, e `ApiError` para os demais erros
- [ ] T021 [P] [US1] Criar `frontend/src/components/clients/ClientForm.tsx` (formulário compartilhado cadastro/edição, props `initialValues?`, `onSubmit`, `submitLabel`, `serverErrors?`): campos nome completo (obrigatório), nome social, data de nascimento, telefone, WhatsApp, e-mail, endereço, cidade, estado (UF, 2 letras), observações gerais; validação no frontend apenas cosmética (nome obrigatório) — autoridade é o backend; exibir erros estruturados do backend por campo/geral
- [ ] T022 [P] [US1] Criar `frontend/src/components/clients/DuplicateWarningDialog.tsx`: diálogo não bloqueante listando `possible_duplicates` (nome, telefone/WhatsApp, e-mail, status via `ClientStatusBadge`, link para `/clientes/{id}`) com ações "Cadastrar mesmo assim" e "Cancelar"
- [ ] T023 [US1] Criar página `frontend/src/app/clientes/novo/page.tsx`: validar sessão via `getCurrentUser` (mesmo padrão de `frontend/src/app/dashboard/page.tsx`, redirecionando para `/login` em 401), renderizar `ClientForm`; ao receber `DuplicateClientError` abrir `DuplicateWarningDialog` e, se confirmado, reenviar o mesmo payload com `confirm_duplicate: true`; em sucesso exibir confirmação e navegar para `/clientes/{id}` (depende de T020–T022)
- [ ] T024 [P] [US1] Testes de componente em `frontend/tests/unit/ClientForm.test.tsx` (Vitest + RTL, mesmo padrão de `LoginForm.test.tsx`): envia apenas nome completo; bloqueia envio cosmético com nome vazio; renderiza erros do backend; pré-preenche `initialValues` (modo edição)

**Checkpoint**: US1 funcional e testável isoladamente — `POST /api/clients` + `/clientes/novo`.

---

## Phase 4: User Story 2 - Listagem e pesquisa de clientes ativos (Priority: P2)

**Goal**: Listagem paginada somente de ativos com pesquisa parcial e case-insensitive por nome, telefone/WhatsApp ou e-mail (FR-003, FR-004, FR-005, FR-010).

**Independent Test**: Cadastrar 2–3 clientes, abrir `/clientes`, verificar colunas; pesquisar `ana sou` para "Ana Souza"; termo sem correspondência → lista vazia; campo vazio → listagem completa de ativos (quickstart.md § US2).

### Tests for User Story 2 ⚠️

- [ ] T025 [P] [US2] Testes unitários em `backend/tests/unit/test_client_service.py` para `list_clients`: exclui inativos; `q` vazio/só espaços/ausente retorna todos os ativos; correspondência parcial case-insensitive em `full_name`, `phone`, `whatsapp`, `email`; caracteres `%` e `_` no termo são tratados literalmente (escapados); paginação (`total`, `page`, `page_size`) e ordenação estável
- [ ] T026 [P] [US2] Testes de contrato em `backend/tests/contract/test_clients_contracts.py` para `GET /api/clients`: shape `ClientListPage` (`items`, `total`, `page`, `page_size`); `422` para `page=0`, `page_size=0`, `page_size=101`
- [ ] T027 [P] [US2] Testes de integração em `backend/tests/integration/test_clients_api.py` para `GET /api/clients`: `401` sem sessão; cliente desativado (inserido direto com `is_active=False` via `db_session`) não aparece; pesquisa `q=ana sou` retorna "Ana Souza"; termo sem match retorna `items=[]` com `200`

### Implementation for User Story 2

- [ ] T028 [US2] Adicionar `ClientListPage` (`items: list[ClientListItem]`, `total: int`, `page: int`, `page_size: int`) em `backend/src/schemas/client.py`
- [ ] T029 [US2] Implementar `list_clients(db, q: str | None, page: int, page_size: int) -> tuple[list[Client], int]` em `backend/src/services/client_service.py`: filtro fixo `is_active = true` (FR-004); quando `q.strip()` não vazio, `ILIKE '%termo%'` (termo com `%`/`_`/`\` escapados, parâmetro via ORM) com `OR` entre `full_name`, `phone`, `whatsapp`, `email` (research.md item 5); `total` via `count()`; ordenação por `full_name` e `id` (depende de T028)
- [ ] T030 [US2] Implementar `GET /api/clients` em `backend/src/api/clients.py` com query params `q: str | None`, `page: int = Query(1, ge=1)`, `page_size: int = Query(20, ge=1, le=100)` e `response_model=ClientListPage` (depende de T029)
- [ ] T031 [P] [US2] Adicionar `listClients(params: { q?: string; page?: number; pageSize?: number }): Promise<ClientListPage>` em `frontend/src/lib/api-client.ts`
- [ ] T032 [P] [US2] Criar `frontend/src/components/clients/ClientSearchInput.tsx` (input controlado com debounce ~300ms; valor vazio dispara listagem padrão)
- [ ] T033 [P] [US2] Criar `frontend/src/components/clients/ClientTable.tsx` com colunas nome (link para `/clientes/{id}`), telefone/WhatsApp, e-mail, data de cadastro (formatada `pt-BR`), status (`ClientStatusBadge`), estado vazio ("Nenhum cliente encontrado") e controles de paginação
- [ ] T034 [US2] Criar página `frontend/src/app/clientes/page.tsx`: validar sessão via `getCurrentUser` (redirecionar para `/login` em 401), compor `ClientSearchInput` + `ClientTable` + botão "Novo cliente" (`/clientes/novo`), sincronizando `q`/`page` com a URL (`searchParams`) (depende de T031–T033)

**Checkpoint**: US1 + US2 funcionando — cadastro e localização de clientes.

---

## Phase 5: User Story 3 - Visualização da ficha completa do cliente (Priority: P2)

**Goal**: Ficha completa com dados pessoais, contato, anamnese, consentimento e observações; acessível também para inativos, com indicação visível do status (FR-006, FR-007, FR-022).

**Independent Test**: Abrir `/clientes/{id}` de um cliente recém-criado → todos os campos visíveis (vazios sinalizados como "Não informado"); cliente inativo → ficha acessível com badge "Inativo"; UUID inexistente → mensagem "cliente não encontrado" (quickstart.md § US3).

### Tests for User Story 3 ⚠️

- [ ] T035 [P] [US3] Testes de contrato em `backend/tests/contract/test_clients_contracts.py` para `GET /api/clients/{clientId}`: shape `ClientDetailResponse` com `anamnesis`/`consent` `null` quando não preenchidos; `404` com `ErrorResponse` (`detail` string, sem stack trace); `422` para `clientId` não-UUID
- [ ] T036 [P] [US3] Testes de integração em `backend/tests/integration/test_clients_api.py` para `GET /api/clients/{clientId}`: `401` sem sessão; `200` para cliente ativo; `200` com `is_active=false` para cliente inativo (FR-007); `404` para UUID inexistente; ficha inclui anamnese/consentimento quando existentes (inseridos direto via `db_session`)

### Implementation for User Story 3

- [ ] T037 [US3] Implementar `GET /api/clients/{client_id}` (`client_id: uuid.UUID`) em `backend/src/api/clients.py` com `response_model=ClientDetailResponse`, usando `client_service.get_client` (T009) e o helper 404
- [ ] T038 [P] [US3] Adicionar `getClient(id: string, init?: { cookieHeader?: string }): Promise<ClientDetail>` em `frontend/src/lib/api-client.ts` (suportando chamada a partir de Server Component, mesmo padrão de `getCurrentUser`), lançando `ApiError` com `status` 404
- [ ] T039 [US3] Criar página `frontend/src/app/clientes/[id]/page.tsx`: validar sessão (redirecionar para `/login` em 401); em 404 exibir "Cliente não encontrado" sem detalhes internos; renderizar seções "Dados pessoais", "Contato", "Anamnese", "Consentimento", "Observações gerais", mostrando "Não informado" para campos vazios, `ClientStatusBadge` em destaque (e aviso visível quando inativo), link "Editar" para `/clientes/{id}/editar` e link de volta para `/clientes`; anamnese exibida exatamente como informada, sem nenhuma interpretação (depende de T038)

**Checkpoint**: US1–US3 funcionando — cadastrar, localizar e consultar a ficha.

---

## Phase 6: User Story 4 - Registro de anamnese, consentimento e observações (Priority: P3)

**Goal**: Upsert do registro atual de anamnese e consentimento (sem histórico) e edição de observações gerais (FR-011, FR-012, FR-013, FR-014, FR-018, FR-020).

**Independent Test**: Na ficha de um cliente existente, salvar apenas "alergias" → ficha mostra o valor e demais campos vazios; salvar consentimento `aceito` com data/hora → ficha reflete; salvar de novo com outros valores → apenas os novos aparecem; status inválido → erro estruturado (quickstart.md § US4).

### Tests for User Story 4 ⚠️

- [ ] T040 [P] [US4] Testes unitários em `backend/tests/unit/test_client_service.py` para `upsert_anamnesis`/`upsert_consent`: primeira chamada cria o registro, segunda substitui todos os valores (campos omitidos passam a `None` — semântica de `PUT`) mantendo o mesmo `client_id` e um único registro por cliente; `updated_at` avança; conteúdo textual armazenado exatamente como informado (sem trim/transformação de texto de anamnese); `ClientNotFoundError` para cliente inexistente
- [ ] T041 [P] [US4] Testes de contrato em `backend/tests/contract/test_clients_contracts.py` para `PUT /api/clients/{clientId}/anamnesis` e `PUT /api/clients/{clientId}/consent`: shapes `AnamnesisResponse`/`ConsentResponse`; `422` para `status` fora de `pendente|aceito|recusado|revogado`, `status` ausente e `consented_at` inválido
- [ ] T042 [P] [US4] Testes de integração em `backend/tests/integration/test_clients_api.py`: `401` sem sessão e `403` sem CSRF em ambos os `PUT`; `404` para cliente inexistente; upsert parcial de anamnese refletido em `GET /api/clients/{id}`; consentimento substituído (sem histórico); upsert permitido em cliente inativo; `PATCH /api/clients/{id}` com apenas `general_notes` atualiza observações (FR-013)

### Implementation for User Story 4

- [ ] T043 [US4] Adicionar a `backend/src/schemas/client.py`: `AnamnesisRequest` (`allergies`, `skin_notes`, `healing_notes`, `medications`, `other_notes` — todos `str | None`, opcionais, com limite de tamanho razoável, sem validação de conteúdo — FR-011) e `ConsentRequest` (`status: ConsentStatus` obrigatório — "exclusivamente os valores `pendente`, `aceito`, `recusado` ou `revogado`" (FR-018); `consented_at: datetime | None`; `term_version: str | None`; `note: str | None`)
- [ ] T044 [US4] Adicionar `ClientUpdateRequest` em `backend/src/schemas/client.py` (usado para observações gerais — FR-013 — e reutilizado por US5): todos os campos de `ClientCreateRequest` exceto `confirm_duplicate`, todos opcionais; `full_name` com `minLength: 1` e não-nulo quando enviado; demais nullable; mesmos validadores de T008; `model_config = ConfigDict(extra="forbid")` para impedir alteração de `is_active` por esta rota (research.md item 7)
- [ ] T045 [US4] Implementar `upsert_anamnesis(db, client_id, data) -> ClientAnamnesis` e `upsert_consent(db, client_id, data) -> ClientConsent` em `backend/src/services/client_service.py`: verificar existência do cliente (`ClientNotFoundError`), criar o registro 1:1 se não existir ou sobrescrever todos os campos do existente (sem histórico — FR-012), avançar `updated_at`; nunca logar o conteúdo (depende de T043)
- [ ] T046 [US4] Implementar `update_client(db, client_id, data: ClientUpdateRequest) -> Client` em `backend/src/services/client_service.py` aplicando apenas `data.model_dump(exclude_unset=True)`, avançando `updated_at`, permitido para clientes ativos e inativos (FR-008), sem checagem de duplicidade (spec § Assumptions) (depende de T044)
- [ ] T047 [US4] Implementar em `backend/src/api/clients.py`: `PUT /api/clients/{client_id}/anamnesis` (`response_model=AnamnesisResponse`), `PUT /api/clients/{client_id}/consent` (`response_model=ConsentResponse`) e `PATCH /api/clients/{client_id}` (`response_model=ClientDetailResponse`), todos com `Depends(verify_csrf)` e helper 404 (depende de T045, T046)
- [ ] T048 [P] [US4] Adicionar `upsertClientAnamnesis(id, payload): Promise<Anamnesis>`, `upsertClientConsent(id, payload): Promise<Consent>` e `updateClient(id, payload: ClientUpdatePayload): Promise<ClientDetail>` em `frontend/src/lib/api-client.ts`
- [ ] T049 [P] [US4] Criar `frontend/src/components/clients/AnamnesisForm.tsx` (client component): textareas para alergias, pele, cicatrização, medicamentos, outras observações; pré-preenchido com os valores atuais; salvar via `upsertClientAnamnesis` e `router.refresh()`; nota de UI deixando claro que são informações relatadas, sem interpretação do sistema
- [ ] T050 [P] [US4] Criar `frontend/src/components/clients/ConsentForm.tsx` (client component): select de status com exatamente `pendente`, `aceito`, `recusado`, `revogado`; `datetime-local` para data/hora; versão do termo; observação; salvar via `upsertClientConsent`, exibir erro estruturado do backend e `router.refresh()`
- [ ] T051 [P] [US4] Criar `frontend/src/components/clients/GeneralNotesForm.tsx` (client component): textarea de observações gerais salvando via `updateClient(id, { general_notes })` e `router.refresh()`
- [ ] T052 [US4] Integrar `AnamnesisForm`, `ConsentForm` e `GeneralNotesForm` nas seções "Anamnese", "Consentimento" e "Observações gerais" de `frontend/src/app/clientes/[id]/page.tsx` (modo leitura + botão "Editar" por seção) (depende de T039, T048–T051)

**Checkpoint**: Ficha completa editável quanto a anamnese, consentimento e observações.

---

## Phase 7: User Story 5 - Edição dos dados cadastrais do cliente (Priority: P4)

**Goal**: Editar dados pessoais/de contato de clientes ativos ou inativos, com validação backend e sem alterar dados em caso de erro (FR-002, FR-008).

**Independent Test**: Abrir `/clientes/{id}/editar`, alterar o telefone, salvar → ficha e listagem mostram o novo valor; e-mail malformado → erro estruturado e dados anteriores preservados (quickstart.md § US5).

> O backend de `PATCH /api/clients/{id}` é entregue em US4 (T044, T046, T047), pois observações gerais (FR-013) já o utilizam; esta história cobre os testes de edição cadastral e a tela de edição.

### Tests for User Story 5 ⚠️

- [ ] T053 [P] [US5] Testes de contrato e integração para `PATCH /api/clients/{clientId}` em `backend/tests/contract/test_clients_contracts.py` e `backend/tests/integration/test_clients_api.py`: `200` com `ClientDetailResponse`; campos omitidos permanecem inalterados; campo enviado como `null` é limpo (exceto `full_name`, que não aceita `null`/vazio); `422` para `email` malformado, `state` inválido e `birth_date` futura, sem alterar o registro; `401`/`403`/`404`; edição permitida para cliente inativo; `is_active` no corpo rejeitado com `422`; nenhuma verificação de duplicidade na edição; novo valor refletido em `GET /api/clients`

### Implementation for User Story 5

- [ ] T054 [US5] Criar página `frontend/src/app/clientes/[id]/editar/page.tsx`: validar sessão (redirecionar para `/login` em 401), carregar via `getClient` (404 → "Cliente não encontrado"), renderizar `ClientForm` (T021) com `initialValues`, enviar apenas os campos alterados via `updateClient` (T048) e navegar para `/clientes/{id}` em sucesso; em erro exibir mensagens estruturadas sem perder o que foi digitado

**Checkpoint**: Dados cadastrais editáveis a partir da ficha.

---

## Phase 8: User Story 6 - Desativação e reativação de cliente (Priority: P5)

**Goal**: Desativar/reativar explicitamente, de forma idempotente, sem alterar nenhum outro dado (FR-009, FR-010, FR-019, SC-002, SC-007).

**Independent Test**: Desativar um cliente → some de `/clientes` e da pesquisa; ficha continua acessível com todos os dados e botão "Reativar"; reativar → volta à listagem com os mesmos dados (quickstart.md § US6).

### Tests for User Story 6 ⚠️

- [ ] T055 [P] [US6] Testes unitários em `backend/tests/unit/test_client_service.py` para `set_client_active`: desativar ativo → `is_active=False`; desativar inativo → permanece inativo sem erro (idempotente); reativar ativo → permanece ativo sem erro; nenhum outro campo de `clients`, `client_anamnesis` ou `client_consents` é alterado (comparar snapshot antes/depois, exceto `updated_at` de `clients`)
- [ ] T056 [P] [US6] Testes de integração em `backend/tests/integration/test_clients_api.py` para `POST /api/clients/{id}/deactivate` e `POST /api/clients/{id}/activate`: `200` com `ClientDetailResponse`; idempotência; `401`/`403`/`404`; após desativar, cliente ausente em `GET /api/clients` (com e sem `q`) mas presente em `GET /api/clients/{id}` com anamnese/consentimento intactos; após reativar, volta a `GET /api/clients`

### Implementation for User Story 6

- [ ] T057 [US6] Implementar `set_client_active(db, client_id, active: bool) -> Client` em `backend/src/services/client_service.py` (altera apenas `is_active`; se já no estado desejado, retorna sem erro) e rotas `POST /api/clients/{client_id}/deactivate` e `POST /api/clients/{client_id}/activate` em `backend/src/api/clients.py`, ambas com `Depends(verify_csrf)`, `status_code=200` e `response_model=ClientDetailResponse`; nenhum endpoint `DELETE`
- [ ] T058 [P] [US6] Adicionar `deactivateClient(id): Promise<ClientDetail>` e `activateClient(id): Promise<ClientDetail>` em `frontend/src/lib/api-client.ts`
- [ ] T059 [US6] Criar `frontend/src/components/clients/ClientStatusActions.tsx` (client component): exibe "Desativar cliente" (com confirmação explicando que nenhum dado será apagado) quando ativo e "Reativar cliente" quando inativo; chama `deactivateClient`/`activateClient` e `router.refresh()`; integrar na ficha `frontend/src/app/clientes/[id]/page.tsx` (depende de T039, T058)

**Checkpoint**: Todas as user stories funcionais e testáveis de forma independente.

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Integração com o dashboard, segurança, qualidade e validação final.

- [ ] T060 Tornar funcional o card "Clientes" do dashboard em `frontend/src/app/dashboard/page.tsx`: renderizar "Clientes" como link para `/clientes` (ex.: envolvendo `RoadmapCard` em `next/link` ou adicionando prop opcional `href` em `frontend/src/components/dashboard/RoadmapCard.tsx`, atualizando o comentário "não-funcional" do componente), mantendo os demais cards de fases futuras não funcionais
- [ ] T061 [P] Teste de autenticação abrangente em `backend/tests/integration/test_clients_api.py`: parametrizar TODAS as 8 operações de `contracts/clients-api.yaml` sem cookie de sessão e verificar `401` com `ErrorResponse` (SC-003); parametrizar todas as rotas mutáveis sem `origin` válido e verificar `403`
- [ ] T062 [P] Revisão de privacidade em `backend/src/services/client_service.py` e `backend/src/api/clients.py`: confirmar que nenhum `logger` registra payloads de cliente/anamnese/consentimento e que nenhuma resposta retorna modelo ORM diretamente (sempre via schema — Princípio VIII)
- [ ] T063 [P] Rodar linters/formatadores: `ruff check` + `black --check` em `backend/` e `npm run lint` + prettier check + `tsc --noEmit` em `frontend/`, corrigindo apontamentos (sem `any` no TypeScript)
- [ ] T064 Rodar a suíte completa (`pytest tests/unit tests/integration tests/contract -v` em `backend/`, `npm run test` em `frontend/`) e executar manualmente todos os cenários de `specs/002-gestao-clientes/quickstart.md`, incluindo edge cases e verificações de segurança/privacidade

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: sem dependências.
- **Foundational (Phase 2)**: depende do Setup — BLOQUEIA todas as user stories.
- **User Stories (Phase 3–8)**: dependem apenas da Phase 2; podem ser feitas em ordem de prioridade (P1 → P5) ou em paralelo.
- **Polish (Phase 9)**: depende das user stories desejadas.

### User Story Dependencies

- **US1 (P1)**: após Phase 2 — sem dependência de outras histórias. 🎯 MVP.
- **US2 (P2)**: após Phase 2 — independente (testes inserem clientes via `db_session`); a UI linka para `/clientes/novo` (US1) e `/clientes/{id}` (US3), mas funciona sem eles.
- **US3 (P2)**: após Phase 2 — independente (testes inserem dados diretamente); é o "host" visual das US4/US5/US6.
- **US4 (P3)**: backend independente após Phase 2 (entrega também o `PATCH /api/clients/{id}`, reutilizado por US5); a UI integra-se à ficha de US3 (T039).
- **US5 (P4)**: depende do `PATCH` entregue em US4 (T044, T046, T047); a página de edição reutiliza `ClientForm` (T021, US1), `getClient` (T038, US3) e `updateClient` (T048, US4).
- **US6 (P5)**: backend independente após Phase 2; os botões são integrados na ficha (T039, US3).

### Within Each User Story

- Testes escritos primeiro e FALHANDO antes da implementação.
- Schemas → serviço → rota (backend); api-client → componentes → página (frontend).
- `backend/src/schemas/client.py`, `backend/src/services/client_service.py`, `backend/src/api/clients.py` e `frontend/src/lib/api-client.ts` são arquivos compartilhados entre histórias: tasks que os editam dentro de uma mesma história são sequenciais, e histórias paralelas precisam coordenar merges nesses arquivos.

### Parallel Opportunities

- Phase 2: T003, T004, T005 (models) em paralelo; T011, T012, T013 (frontend) em paralelo com toda a trilha de backend.
- Dentro de cada história: todas as tasks de teste marcadas [P]; trilha de frontend ([P]) em paralelo com a trilha de backend.
- Após a Phase 2, backends de US1–US6 podem ser divididos entre pessoas, respeitando os arquivos compartilhados acima.

---

## Parallel Example: User Story 1

```bash
# Testes de US1 juntos (devem falhar primeiro):
Task: "T014 Testes unitários de duplicidade em backend/tests/unit/test_client_service.py"
Task: "T015 Testes de contrato de POST /api/clients em backend/tests/contract/test_clients_contracts.py"
Task: "T016 Testes de integração de POST /api/clients em backend/tests/integration/test_clients_api.py"

# Frontend de US1 em paralelo com o backend (T017 → T018 → T019):
Task: "T020 createClient em frontend/src/lib/api-client.ts"
Task: "T021 ClientForm em frontend/src/components/clients/ClientForm.tsx"
Task: "T022 DuplicateWarningDialog em frontend/src/components/clients/DuplicateWarningDialog.tsx"
Task: "T024 Testes em frontend/tests/unit/ClientForm.test.tsx"
```

## Parallel Example: User Story 2

```bash
Task: "T025 Testes unitários de list_clients em backend/tests/unit/test_client_service.py"
Task: "T026 Testes de contrato de GET /api/clients em backend/tests/contract/test_clients_contracts.py"
Task: "T027 Testes de integração de GET /api/clients em backend/tests/integration/test_clients_api.py"
Task: "T031 listClients em frontend/src/lib/api-client.ts"
Task: "T032 ClientSearchInput em frontend/src/components/clients/ClientSearchInput.tsx"
Task: "T033 ClientTable em frontend/src/components/clients/ClientTable.tsx"
```

## Parallel Example: User Story 4

```bash
Task: "T040 Testes unitários de upsert em backend/tests/unit/test_client_service.py"
Task: "T041 Testes de contrato de anamnese/consentimento em backend/tests/contract/test_clients_contracts.py"
Task: "T042 Testes de integração em backend/tests/integration/test_clients_api.py"
Task: "T049 AnamnesisForm em frontend/src/components/clients/AnamnesisForm.tsx"
Task: "T050 ConsentForm em frontend/src/components/clients/ConsentForm.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Phase 1: Setup (T001–T002)
2. Phase 2: Foundational (T003–T013) — CRÍTICO
3. Phase 3: US1 (T014–T024)
4. **PARAR e VALIDAR**: quickstart.md § US1 (cadastro, validação, 401, alerta de duplicidade, confirmação)
5. Demo: a base cadastral já pode começar a ser construída

### Incremental Delivery

1. Setup + Foundational → base pronta
2. US1 → cadastro (MVP)
3. US2 + US3 (ambas P2) → localizar e consultar clientes — uso diário real
4. US4 → anamnese/consentimento/observações
5. US5 → edição cadastral
6. US6 → desativar/reativar
7. Phase 9 → dashboard, segurança, lint, validação final

### Parallel Team Strategy

1. Todos concluem Setup + Foundational.
2. Em seguida: Dev A → US1; Dev B → US2 + US3; Dev C → backend de US4–US6.
3. Coordenar edições nos arquivos compartilhados (`schemas/client.py`, `services/client_service.py`, `api/clients.py`, `lib/api-client.ts`).

---

## Notes

- [P] = arquivos diferentes, sem dependências pendentes.
- [USx] mapeia a task para a user story, para rastreabilidade.
- Verificar que os testes falham antes de implementar.
- Commits pequenos, um por task ou grupo lógico (constitution § Workflow de Git).
- Nunca antecipar entidades de fases futuras (Tatuagem, Sessão, Financeiro, Foto, Lembrete) — apenas `clients.id` estável e `client_consents` em tabela própria (FR-020).
