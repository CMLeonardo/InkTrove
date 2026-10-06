---

description: "Task list template for feature implementation"
---

# Tasks: Fase 02 - Gestão de Clientes

**Input**: Design documents from `/specs/002-gestao-clientes/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/clients-api.yaml, quickstart.md

**Tests**: Incluídas. A constitution (Princípio VI — Disciplina de Testes) exige
explicitamente testes unitários para regras de negócio (duplicidade, status
ativo/inativo, upsert de anamnese/consentimento) e testes de integração para APIs
antes de a feature ser considerada concluída (mesmo padrão já aplicado na Fase 01).

**Organization**: Tarefas agrupadas por user story (spec.md) para permitir
implementação e teste independentes de cada uma.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Pode rodar em paralelo (arquivos diferentes, sem dependência de tarefas incompletas)
- **[Story]**: A qual user story a tarefa pertence (US1–US6)
- Caminhos de arquivo exatos incluídos em cada descrição

## Path Conventions

Conforme `plan.md` § Project Structure (Web application, mesma estrutura da Fase 01):
- Backend: `backend/src/`, `backend/tests/`, `backend/alembic/`
- Frontend: `frontend/src/`, `frontend/tests/`

Toda a infraestrutura compartilhada (autenticação, CSRF, container, config, formato
de erro) já existe da Fase 01 e é reaproveitada sem alteração — não é recriada aqui.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Estrutura de diretórios nova exigida por esta feature. Backend e
frontend já foram inicializados na Fase 01 (nenhuma dependência nova — `research.md`
item 9); apenas o frontend precisa de diretórios novos.

- [X] T001 [P] Criar a estrutura de diretórios do frontend para clientes: `frontend/src/app/clientes/`, `frontend/src/app/clientes/novo/`, `frontend/src/app/clientes/[id]/`, `frontend/src/app/clientes/[id]/editar/`, `frontend/src/components/clients/` conforme `plan.md` § Project Structure

**Checkpoint**: Diretórios prontos; nenhuma lógica de negócio ainda.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Modelos de dados, migration, contratos de schema e esqueleto de rota
que TODAS as user stories desta feature exigem (cadastro, listagem, ficha, edição,
anamnese/consentimento e desativação/reativação dependem todos da entidade `Client`).

**⚠️ CRITICAL**: Nenhuma user story pode começar antes desta fase estar completa.

- [X] T002 [P] Criar model `Client` em `backend/src/models/client.py` com os campos de `data-model.md` § `clients`: `id` (UUID, PK, default `gen_random_uuid()`), `full_name` (`varchar`, `NOT NULL`), `social_name` (nullable), `birth_date` (`date`, nullable), `phone` (nullable), `whatsapp` (nullable), `email` (nullable), `address` (nullable), `city` (nullable), `state` (`varchar(2)`, nullable), `general_notes` (`text`, nullable), `is_active` (`boolean`, `NOT NULL`, default `true`), `created_at`/`updated_at` (`timestamptz`, `NOT NULL`, default `now()`); índices `btree` em `is_active`, `full_name`, `phone`, `whatsapp`, `email`; nenhuma constraint `UNIQUE` sobre `full_name`/`phone`/`whatsapp`/`email` (FR-024)
- [X] T003 [P] Criar model `ClientAnamnesis` em `backend/src/models/client_anamnesis.py` com os campos de `data-model.md` § `client_anamnesis`: `id` (UUID, PK), `client_id` (`UNIQUE NOT NULL`, FK `clients.id` `ON DELETE RESTRICT`), `allergies`, `skin_notes`, `healing_notes`, `medications`, `other_notes` (todos `text`, nullable), `created_at`/`updated_at` (`NOT NULL`, default `now()`)
- [X] T004 [P] Criar model `ClientConsent` em `backend/src/models/client_consent.py` com os campos de `data-model.md` § `client_consents`: `id` (UUID, PK), `client_id` (`UNIQUE NOT NULL`, FK `clients.id` `ON DELETE RESTRICT`), `status` (enum nativo do Postgres `client_consent_status` com os valores exatos `pendente`, `aceito`, `recusado`, `revogado`, `NOT NULL`, default `pendente` — FR-018), `consented_at` (`timestamptz`, nullable), `term_version` (nullable), `note` (`text`, nullable), `created_at`/`updated_at` (`NOT NULL`, default `now()`)
- [X] T005 Gerar migration Alembic em `backend/alembic/versions/` criando as tabelas `clients`, `client_anamnesis` e `client_consents`, incluindo o enum `client_consent_status`, todas as FKs `ON DELETE RESTRICT` e os índices definidos em T002–T004 (depende de T002, T003, T004)
- [X] T006 [P] Criar `backend/src/schemas/client.py` com todos os schemas de `contracts/clients-api.yaml`: `ClientCreateRequest` (`full_name` obrigatório, `minLength=1`; `social_name`/`birth_date`/`phone`/`whatsapp`/`email`/`address`/`city`/`state`/`general_notes` opcionais; `confirm_duplicate: bool = false`), `ClientUpdateRequest` (todos os campos opcionais, apenas os enviados são alterados), `ClientListItem`, `ClientListPage` (`items`, `total`, `page`, `page_size`), `ClientDetailResponse` (inclui `anamnesis`/`consent` aninhados e opcionais), `DuplicateWarningResponse` (`detail`, `possible_duplicates: list[ClientListItem]`), `AnamnesisRequest`/`AnamnesisResponse`, `ConsentRequest`/`ConsentResponse` (`status` restrito a `pendente`/`aceito`/`recusado`/`revogado` — FR-018) — nunca expõem modelos ORM diretamente (Princípio VIII)
- [X] T007 Criar o esqueleto do router em `backend/src/api/clients.py` (`APIRouter(prefix="/clients", tags=["clients"])`, sem rotas ainda) e registrá-lo em `backend/src/main.py` sob o prefixo `/api` (mesmo padrão de `auth_router`)
- [X] T008 [P] Estender `frontend/src/lib/api-client.ts` com as interfaces TypeScript correspondentes aos schemas de T006 (`ClientListItem`, `ClientListPage`, `ClientDetailResponse`, `DuplicateWarningResponse`, `AnamnesisResponse`, `ConsentResponse`), sem funções de chamada ainda
- [X] T009 [P] Estender `PROTECTED_PATHS` em `frontend/src/middleware.ts` para incluir `/clientes` (checagem preliminar de presença de cookie, mesmo padrão já usado para `/dashboard`)

**Checkpoint**: Modelos, migration, schemas e esqueleto de rota prontos — as user stories podem começar.

---

## Phase 3: User Story 1 - Cadastro de novo cliente (Priority: P1) 🎯 MVP

**Goal**: Permitir que o usuário autenticado cadastre um cliente informando apenas o
nome completo (demais campos opcionais), com alerta não bloqueante de possível
duplicidade (FR-001, FR-002, FR-015, FR-016, FR-021, FR-023, FR-024).

**Independent Test**: Fazer login, acessar `/clientes/novo`, cadastrar um cliente
apenas com nome completo → cliente criado com `is_active=true`; cadastrar outro
cliente com nome/telefone/e-mail coincidente → alerta de duplicidade exibido; confirmar
mesmo assim → cliente criado normalmente.

### Tests for User Story 1 ⚠️

> **NOTE: Escrever estes testes PRIMEIRO, confirmar que falham antes de implementar**

- [X] T010 [P] [US1] Teste unitário de normalização de duplicidade em `backend/tests/unit/test_client_service.py`: `full_name`/`email` comparados via `lower(trim(...))`; `phone`/`whatsapp` comparados apenas pelos dígitos, ignorando formatação (`research.md` item 2)
- [X] T011 [P] [US1] Teste de contrato de `POST /api/clients` em `backend/tests/contract/test_clients_contracts.py` validando os schemas de `contracts/clients-api.yaml` (`201` → `ClientDetailResponse`; `401`/`422` → `ErrorResponse`; `409` → `DuplicateWarningResponse`)
- [X] T012 [US1] Teste de integração em `backend/tests/integration/test_clients_api.py`: `POST /api/clients` apenas com `full_name` → `201`, `is_active=true`, `created_at` preenchido (Acceptance Scenario 1; FR-001, FR-021)
- [X] T013 [US1] Teste de integração em `backend/tests/integration/test_clients_api.py`: `full_name` ausente, ou `email`/`birth_date`/`state` em formato inválido → `422`, sem criar registro (Acceptance Scenario 2; FR-002, FR-016)
- [X] T014 [US1] Teste de integração em `backend/tests/integration/test_clients_api.py`: `POST /api/clients` sem sessão válida → `401` (Acceptance Scenario 3; FR-015)
- [X] T015 [US1] Teste de integração em `backend/tests/integration/test_clients_api.py`: segundo cadastro com `full_name`, `phone`, `whatsapp` ou `email` coincidente (normalizado) com um cliente existente → `409` com `possible_duplicates` preenchido, sem criar o registro (Acceptance Scenario 4; FR-023)
- [X] T016 [US1] Teste de integração em `backend/tests/integration/test_clients_api.py`: reenvio da mesma requisição com `confirm_duplicate: true` → `201`, criando o cliente normalmente como registro independente (Acceptance Scenario 5)

### Implementation for User Story 1

- [X] T017 [US1] Implementar `check_possible_duplicate()` e `create_client()` em `backend/src/services/client_service.py`: verifica `full_name`/`phone`/`whatsapp`/`email` normalizados contra **todos** os clientes, ativos e inativos (`research.md` item 2); levanta `DuplicateFoundError` (com a lista de possíveis duplicados) quando há coincidência e `confirm_duplicate=False`; caso contrário, cria o cliente com `is_active=true` (depende de T002, T006)
- [X] T018 [US1] Implementar rota `POST /api/clients` em `backend/src/api/clients.py`, com as dependencies `verify_csrf` e `get_current_user` aplicadas; trata `DuplicateFoundError` como `409` (`DuplicateWarningResponse`) e sucesso como `201` (`ClientDetailResponse`) (depende de T017, T007)
- [X] T019 [P] [US1] Implementar `createClient()` em `frontend/src/lib/api-client.ts`, retornando o `DuplicateWarningResponse` (em vez de lançar erro) quando a resposta for `409` (depende de T008)
- [X] T020 [P] [US1] Implementar `ClientForm.tsx` em `frontend/src/components/clients/ClientForm.tsx`: campos de dados pessoais/contato (`full_name` obrigatório; demais opcionais), reutilizável para cadastro e edição
- [X] T021 [P] [US1] Implementar `DuplicateWarningDialog.tsx` em `frontend/src/components/clients/DuplicateWarningDialog.tsx`: exibe a lista `possible_duplicates` e as opções de confirmar ou cancelar o cadastro
- [X] T022 [US1] Implementar `frontend/src/app/clientes/novo/page.tsx`: usa `ClientForm` e, em resposta `409` de `createClient()`, exibe `DuplicateWarningDialog`; ao confirmar, reenvia com `confirm_duplicate: true` (depende de T019, T020, T021)

**Checkpoint**: User Story 1 completa e testável de forma independente.

---

## Phase 4: User Story 2 - Listagem e pesquisa de clientes ativos (Priority: P2)

**Goal**: Listar clientes ativos (nome, telefone/WhatsApp, e-mail, data de cadastro,
status) e pesquisar por nome/telefone/e-mail com correspondência parcial e
case-insensitive (FR-003, FR-004, FR-005).

**Independent Test**: Cadastrar alguns clientes, acessar `/clientes`, ver todos
listados; desativar um → some da lista; pesquisar por um trecho parcial (qualquer
caixa) de nome/telefone/e-mail → encontrar o cliente correspondente.

### Tests for User Story 2 ⚠️

- [X] T023 [P] [US2] Teste de contrato de `GET /api/clients` em `backend/tests/contract/test_clients_contracts.py` (`200` → `ClientListPage`; `401` → `ErrorResponse`)
- [X] T024 [US2] Teste de integração em `backend/tests/integration/test_clients_api.py`: listagem retorna `full_name`, `phone`, `whatsapp`, `email`, `created_at`, `is_active` de todos os clientes ativos (Acceptance Scenario 1; FR-003)
- [X] T025 [US2] Teste de integração em `backend/tests/integration/test_clients_api.py`: cliente desativado não aparece na listagem padrão (Acceptance Scenario 2; FR-004, FR-010)
- [X] T026 [US2] Teste de integração em `backend/tests/integration/test_clients_api.py`: `?q=` com um trecho parcial, em caixa diferente da cadastrada, de nome/telefone/e-mail retorna o cliente correspondente (Acceptance Scenario 3; FR-005)
- [X] T027 [US2] Teste de integração em `backend/tests/integration/test_clients_api.py`: `?q=` sem correspondência retorna lista vazia, sem erro (Acceptance Scenario 4)
- [X] T028 [US2] Teste de integração em `backend/tests/integration/test_clients_api.py`: `?q=` vazio ou ausente retorna a listagem padrão completa de clientes ativos (Acceptance Scenario 5; FR-005)

### Implementation for User Story 2

- [X] T029 [US2] Implementar `list_clients(q, page, page_size)` em `backend/src/services/client_service.py`: filtra `is_active=true`; quando `q` informado, aplica `ILIKE '%q%'` (case-insensitive) em `full_name`, `phone`, `whatsapp` e `email` combinados com `OR`; pagina com `page` (padrão `1`) e `page_size` (padrão `20`, máximo `100`) (depende de T002)
- [X] T030 [US2] Implementar rota `GET /api/clients` em `backend/src/api/clients.py` com parâmetros de query `q`, `page`, `page_size` (depende de T029, T007)
- [X] T031 [P] [US2] Implementar `listClients()` em `frontend/src/lib/api-client.ts` (depende de T008)
- [X] T032 [P] [US2] Implementar `ClientTable.tsx` e `ClientStatusBadge.tsx` em `frontend/src/components/clients/`
- [X] T033 [P] [US2] Implementar `ClientSearchInput.tsx` em `frontend/src/components/clients/ClientSearchInput.tsx`
- [X] T034 [US2] Implementar `frontend/src/app/clientes/page.tsx`: lista clientes ativos com `ClientTable`, campo de pesquisa (`ClientSearchInput`), link para `/clientes/novo` e para a ficha de cada cliente (depende de T031, T032, T033)

**Checkpoint**: User Stories 1 e 2 funcionam de forma independente.

---

## Phase 5: User Story 3 - Visualização da ficha completa do cliente (Priority: P2)

**Goal**: Exibir, em um só lugar, dados pessoais, contato, anamnese, consentimento e
observações gerais de um cliente, inclusive quando inativo (FR-006, FR-007, FR-022).

**Independent Test**: Cadastrar um cliente, abrir sua ficha por `id` → todos os
campos exibidos (mesmo vazios); desativá-lo → ficha continua acessível com indicação
de inativo; usar um `id` inexistente → erro estruturado de não encontrado.

### Tests for User Story 3 ⚠️

- [X] T035 [P] [US3] Teste de contrato de `GET /api/clients/{clientId}` em `backend/tests/contract/test_clients_contracts.py` (`200` → `ClientDetailResponse`; `401`/`404` → `ErrorResponse`)
- [X] T036 [US3] Teste de integração em `backend/tests/integration/test_clients_api.py`: ficha de cliente recém-cadastrado retorna todos os campos, com `anamnesis`/`consent` nulos (Acceptance Scenario 1; FR-006)
- [X] T037 [US3] Teste de integração em `backend/tests/integration/test_clients_api.py`: ficha de cliente desativado continua acessível, com `is_active=false` (Acceptance Scenario 2; FR-007)
- [X] T038 [US3] Teste de integração em `backend/tests/integration/test_clients_api.py`: `GET /api/clients/{id-inexistente}` → `404` estruturado, sem detalhes internos (Acceptance Scenario 3; FR-022)

### Implementation for User Story 3

- [X] T039 [US3] Implementar `get_client(client_id)` em `backend/src/services/client_service.py`: busca o cliente com `anamnesis`/`consent` relacionados (`selectinload`); levanta `ClientNotFoundError` se não existir (depende de T002, T003, T004)
- [X] T040 [US3] Implementar rota `GET /api/clients/{clientId}` em `backend/src/api/clients.py`, tratando `ClientNotFoundError` como `404` (depende de T039, T007)
- [X] T041 [P] [US3] Implementar `getClient()` em `frontend/src/lib/api-client.ts`, tratando `404` (retorna `null`, mesmo padrão de `getCurrentUser`) (depende de T008)
- [X] T042 [US3] Implementar `frontend/src/app/clientes/[id]/page.tsx`: exibe dados pessoais, contato, anamnese, consentimento e observações gerais, com indicação visível de status ativo/inativo; trata cliente não encontrado (depende de T041)

**Checkpoint**: User Stories 1–3 funcionam de forma independente.

---

## Phase 6: User Story 4 - Registro de anamnese, consentimento e observações (Priority: P3)

**Goal**: Registrar/atualizar anamnese, consentimento (estado atual, sem histórico) e
observações gerais de um cliente existente, sem qualquer interpretação automática dos
dados (FR-011, FR-012, FR-013, FR-014, FR-018).

**Independent Test**: Abrir a ficha de um cliente, preencher anamnese (subconjunto de
campos), registrar consentimento com um dos 4 status válidos, adicionar uma observação
geral → ficha reflete exatamente o que foi informado; repetir com novos valores →
apenas os mais recentes ficam salvos (sem histórico).

### Tests for User Story 4 ⚠️

- [X] T043 [US4] Teste de contrato de `PATCH /api/clients/{clientId}` em `backend/tests/contract/test_clients_contracts.py` (`200` → `ClientDetailResponse`; `401`/`403`/`404`/`422` → `ErrorResponse`)
- [X] T044 [US4] Teste de contrato de `PUT /api/clients/{clientId}/anamnesis` e `PUT /api/clients/{clientId}/consent` em `backend/tests/contract/test_clients_contracts.py` (`200`; `401`/`403`/`404`/`422` → `ErrorResponse`) (mesmo arquivo de T043 — não paralelo)
- [X] T045 [US4] Teste de integração em `backend/tests/integration/test_clients_api.py`: `PUT .../anamnesis` preenchendo apenas `allergies` → ficha reflete esse campo, demais campos nulos (Acceptance Scenario 1; FR-011, FR-014)
- [X] T046 [US4] Teste de integração em `backend/tests/integration/test_clients_api.py`: `PUT .../consent` com `status="aceito"` e `consented_at` → ficha reflete esse estado atual (Acceptance Scenario 2; FR-012, FR-018)
- [X] T047 [US4] Teste de integração em `backend/tests/integration/test_clients_api.py`: repetir `PUT` de anamnese e de consentimento com novos valores → ficha mostra apenas os valores mais recentes, sem manter os anteriores (Acceptance Scenario 3)
- [X] T048 [US4] Teste de integração em `backend/tests/integration/test_clients_api.py`: `PUT .../consent` com `status` fora de `pendente`/`aceito`/`recusado`/`revogado` → `422` (Acceptance Scenario 4; FR-018)
- [X] T049 [US4] Teste de integração em `backend/tests/integration/test_clients_api.py`: `PATCH /api/clients/{id}` alterando apenas `general_notes` → ficha reflete a observação geral (FR-013)

### Implementation for User Story 4

- [X] T050 [US4] Implementar `update_client()` em `backend/src/services/client_service.py`: atualiza somente os campos enviados em `ClientUpdateRequest` (`full_name`, `social_name`, `birth_date`, `phone`, `whatsapp`, `email`, `address`, `city`, `state`, `general_notes`); levanta `ClientNotFoundError` se o cliente não existir (depende de T002, T039)
- [X] T051 [US4] Implementar `upsert_anamnesis()` e `upsert_consent()` em `backend/src/services/client_service.py`: cria o registro 1:1 se não existir, ou substitui integralmente os valores atuais (sem histórico — spec § Regras de Negócio item 2); `upsert_consent` valida `status` contra os 4 valores do enum (depende de T003, T004)
- [X] T052 [US4] Implementar rota `PATCH /api/clients/{clientId}` em `backend/src/api/clients.py` (`verify_csrf` + `get_current_user`), tratando `ClientNotFoundError` como `404` (depende de T050, T007)
- [X] T053 [US4] Implementar rotas `PUT /api/clients/{clientId}/anamnesis` e `PUT /api/clients/{clientId}/consent` em `backend/src/api/clients.py` (`verify_csrf` + `get_current_user`), tratando `ClientNotFoundError` como `404` (depende de T051, T007)
- [X] T054 [P] [US4] Implementar `updateClient()`, `upsertClientAnamnesis()` e `upsertClientConsent()` em `frontend/src/lib/api-client.ts` (depende de T008)
- [X] T055 [P] [US4] Implementar `AnamnesisForm.tsx` e `ConsentForm.tsx` em `frontend/src/components/clients/` — todos os campos individualmente opcionais; `ConsentForm` restringe `status` aos 4 valores válidos (`pendente`/`aceito`/`recusado`/`revogado`)
- [X] T056 [US4] Integrar `AnamnesisForm`, `ConsentForm` e um campo de observações gerais em `frontend/src/app/clientes/[id]/page.tsx`, chamando `upsertClientAnamnesis`/`upsertClientConsent`/`updateClient` (depende de T042, T054, T055)

**Checkpoint**: User Stories 1–4 funcionam de forma independente.

---

## Phase 7: User Story 5 - Edição dos dados cadastrais do cliente (Priority: P4)

**Goal**: Editar dados pessoais e de contato de um cliente existente, ativo ou
inativo (FR-008). Reaproveita o endpoint `PATCH /api/clients/{id}` já implementado
em US4 (T050/T052) — nenhuma rota nova de backend nesta story.

**Independent Test**: Abrir a ficha de um cliente, editar telefone/endereço, salvar →
ficha e listagem refletem o novo valor; submeter um e-mail inválido → erro exibido,
dados anteriores preservados.

### Tests for User Story 5 ⚠️

- [X] T057 [US5] Teste de integração em `backend/tests/integration/test_clients_api.py`: `PATCH /api/clients/{id}` alterando `phone` → `GET /api/clients/{id}` e `GET /api/clients` refletem o novo valor (Acceptance Scenario 1; FR-008) (depende de T052)
- [X] T058 [US5] Teste de integração em `backend/tests/integration/test_clients_api.py`: `PATCH /api/clients/{id}` com `email` malformado → `422`, dados anteriores inalterados (Acceptance Scenario 2; FR-002, FR-016) (depende de T052)

### Implementation for User Story 5

- [X] T059 [US5] Implementar `frontend/src/app/clientes/[id]/editar/page.tsx`: reutiliza `ClientForm` (T020) pré-preenchido com os dados atuais do cliente, chamando `updateClient()` (T054) ao salvar (depende de T020, T054)
- [X] T060 [US5] Adicionar link/botão "Editar" em `frontend/src/app/clientes/[id]/page.tsx` apontando para `/clientes/{id}/editar` (depende de T042, T059)

**Checkpoint**: User Stories 1–5 funcionam de forma independente.

---

## Phase 8: User Story 6 - Desativação e reativação de cliente (Priority: P5)

**Goal**: Desativar um cliente sem apagar dados, e reativá-lo explicitamente sem
alterá-los (FR-009, FR-010, FR-019).

**Independent Test**: Desativar um cliente ativo → some da listagem, ficha continua
íntegra; reativar → volta a aparecer na listagem, dados inalterados; repetir cada
ação sobre um cliente já no estado alvo → sem erro (idempotente).

### Tests for User Story 6 ⚠️

- [X] T061 [P] [US6] Teste de contrato de `POST /api/clients/{clientId}/deactivate` e `POST /api/clients/{clientId}/activate` em `backend/tests/contract/test_clients_contracts.py` (`200`; `401`/`403`/`404` → `ErrorResponse`)
- [X] T062 [US6] Teste de integração em `backend/tests/integration/test_clients_api.py`: `POST .../deactivate` em cliente ativo → `is_active=false`, nenhum outro campo (dados pessoais, contato, anamnese, consentimento, observações) alterado (Acceptance Scenario 1; FR-009)
- [X] T063 [US6] Teste de integração em `backend/tests/integration/test_clients_api.py`: após desativar, o cliente não aparece em `GET /api/clients` (Acceptance Scenario 2; FR-010)
- [X] T064 [US6] Teste de integração em `backend/tests/integration/test_clients_api.py`: `GET /api/clients/{id}` de um cliente desativado retorna todos os dados intactos (Acceptance Scenario 3; FR-007)
- [X] T065 [US6] Teste de integração em `backend/tests/integration/test_clients_api.py`: `POST .../activate` → `is_active=true`, dados inalterados, cliente volta a aparecer em `GET /api/clients` (Acceptance Scenario 4; FR-019)
- [X] T066 [US6] Teste de integração em `backend/tests/integration/test_clients_api.py`: `POST .../deactivate` em cliente já inativo, e `POST .../activate` em cliente já ativo → `200` idempotente, sem erro (spec § Edge Cases)

### Implementation for User Story 6

- [X] T067 [US6] Implementar `deactivate_client()` e `activate_client()` em `backend/src/services/client_service.py`: alteram apenas `is_active`, de forma idempotente (não geram erro se o cliente já estiver no estado alvo) (depende de T002, T039)
- [X] T068 [US6] Implementar rotas `POST /api/clients/{clientId}/deactivate` e `POST /api/clients/{clientId}/activate` em `backend/src/api/clients.py` (`verify_csrf` + `get_current_user`) (depende de T067, T007)
- [X] T069 [P] [US6] Implementar `deactivateClient()` e `activateClient()` em `frontend/src/lib/api-client.ts` (depende de T008)
- [X] T070 [US6] Implementar `ClientStatusActions.tsx` em `frontend/src/components/clients/ClientStatusActions.tsx` (botão "Desativar" ou "Reativar" conforme `is_active`) e integrar em `frontend/src/app/clientes/[id]/page.tsx` (depende de T042, T069)

**Checkpoint**: Todas as 6 user stories funcionam de forma independente.

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Qualidade, segurança e validação final que atravessam todas as user stories.

- [X] T071 [P] Teste unitário de `ClientForm` em `frontend/tests/unit/ClientForm.test.tsx` (renderiza campos, valida `full_name` obrigatório, submete)
- [X] T072 Revisar `backend/src/services/client_service.py` e `backend/src/api/clients.py` para confirmar que nenhum log registra dados de anamnese, consentimento ou dados pessoais do cliente (Princípio I) — confirmado: nenhum `logging`/`print` toca dados de cliente em nenhum arquivo novo
- [X] T073 Rodar `ruff`/`black` no backend e `eslint`/`prettier` no frontend; corrigir violações (Princípio IV) — `ruff check` e `black --check` limpos no backend; `eslint` e `tsc --noEmit` limpos no frontend; `prettier --write` aplicado aos arquivos desta feature
- [X] T074 [P] Revisar `frontend/src/app/clientes/**` e `frontend/src/components/clients/**` para confirmar uso exclusivo dos tokens de `docs/design-system.md` (sem cores/valores ad-hoc) — nenhuma cor hexadecimal ad-hoc encontrada; único valor fora de tokens é o overlay `rgba(0,0,0,0.6)` do `DuplicateWarningDialog` (sem token de backdrop definido no design system) e larguras `px` de layout, ambos já no mesmo padrão usado em `dashboard/page.tsx` da Fase 01
- [ ] T075 Executar a validação de `specs/002-gestao-clientes/quickstart.md` de ponta a ponta (cenários manuais + suíte automatizada `pytest`/`vitest`) — **parcial**: `pytest` (16 passed, 74 skipped por ausência de PostgreSQL/Docker neste ambiente) e `vitest` (7 passed) rodam limpos; os cenários manuais e os testes de integração/contrato que dependem do banco exigem subir o container (`docker/Dockerfile` + `alembic upgrade head`) antes de poderem ser validados de fato — mesma limitação já registrada em `specs/001-auth-dashboard/tasks.md` (T065)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: sem dependências — pode começar imediatamente
- **Foundational (Phase 2)**: depende da conclusão do Setup — BLOQUEIA todas as user stories
- **User Stories (Phase 3–8)**: todas dependem da conclusão do Foundational
  - Podem prosseguir em paralelo (se houver equipe) ou sequencialmente em ordem de prioridade (P1 → P2 → P3 → P4 → P5)
  - Todas reutilizam `backend/src/api/clients.py` e `backend/src/services/client_service.py` criados/estendidos incrementalmente a partir de US1 — na prática, US1 deve existir primeiro mesmo que cada story seja independentemente testável após existir
  - **US5 depende tecnicamente de US4**: o endpoint `PATCH /api/clients/{id}` (T050/T052) é implementado em US4 (observações gerais), e US5 apenas adiciona a tela de edição de dados pessoais/contato reaproveitando esse mesmo endpoint já testado
- **Polish (Phase 9)**: depende de todas as user stories desejadas estarem completas

### User Story Dependencies

- **User Story 1 (P1)**: pode começar após o Foundational — sem dependência de outras stories
- **User Story 2 (P2)**: pode começar após o Foundational; reutiliza `backend/src/api/clients.py` (criado em US1)
- **User Story 3 (P2)**: pode começar após o Foundational; reutiliza `backend/src/api/clients.py`
- **User Story 4 (P3)**: pode começar após o Foundational; reutiliza `client_service.get_client()` (US3) para validar existência do cliente
- **User Story 5 (P4)**: depende do endpoint `PATCH /api/clients/{id}` implementado em US4 (ver acima)
- **User Story 6 (P5)**: pode começar após o Foundational; reutiliza `client_service.get_client()` (US3)

### Within Each User Story

- Testes escritos e falhando ANTES da implementação
- Models (Foundational) antes de services
- Services antes de endpoints
- Endpoints antes da integração frontend

### Parallel Opportunities

- Todas as tarefas `[P]` do Foundational podem rodar em paralelo entre si (T002/T003/T004; T006; T008; T009) — T005 e T007 não são paralelos (dependem dos anteriores ou tocam arquivos compartilhados)
- Testes unitários/contrato `[P]` de cada story podem rodar em paralelo entre si quando em arquivos distintos (ex.: T010 e T011); testes de contrato ou integração que compartilham o mesmo arquivo (`test_clients_contracts.py`, `test_clients_api.py`) dentro da mesma story NÃO são paralelos entre si (ex.: T043/T044)
- Componentes de frontend `[P]` (ex.: `ClientTable.tsx`, `ClientSearchInput.tsx`, `AnamnesisForm.tsx`) são independentes dos arquivos de backend e entre si quando em arquivos distintos
- Funções `[P]` adicionadas a `frontend/src/lib/api-client.ts` em stories diferentes (T019, T031, T041, T054, T069) tocam o mesmo arquivo — paralelas apenas entre stories que não estejam sendo implementadas simultaneamente na prática

---

## Parallel Example: User Story 1

```bash
# Testes de US1 em arquivos distintos podem ser disparados juntos:
Task: "Unit test de normalizacao de duplicidade em backend/tests/unit/test_client_service.py"
Task: "Contract test POST /api/clients em backend/tests/contract/test_clients_contracts.py"

# Componentes de frontend de US1 em arquivos distintos:
Task: "ClientForm.tsx em frontend/src/components/clients/ClientForm.tsx"
Task: "DuplicateWarningDialog.tsx em frontend/src/components/clients/DuplicateWarningDialog.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 apenas)

1. Completar Phase 1: Setup
2. Completar Phase 2: Foundational (CRÍTICO — bloqueia todas as stories)
3. Completar Phase 3: User Story 1 (Cadastro)
4. **PARAR e VALIDAR**: testar US1 de forma independente via `quickstart.md`
5. Demonstrar/avaliar antes de prosseguir

### Incremental Delivery

1. Setup + Foundational → fundação pronta
2. US1 (Cadastro) → testar independentemente → MVP demonstrável
3. US2 (Listagem/Pesquisa) → testar independentemente → incremento
4. US3 (Ficha completa) → testar independentemente → incremento
5. US4 (Anamnese/Consentimento/Observações) → testar independentemente → incremento
6. US5 (Edição) → testar independentemente → incremento
7. US6 (Desativação/Reativação) → testar independentemente → feature completa
8. Cada story agrega valor sem quebrar as anteriores

---

## Notes

- `[P]` = arquivos diferentes, sem dependência de tarefa incompleta
- `[Story]` mapeia a tarefa à user story correspondente para rastreabilidade
- Confirmar que os testes falham antes de implementar (TDD, per constitution Princípio VI)
- Fazer commit após cada tarefa ou grupo lógico de tarefas
- Parar em qualquer checkpoint para validar a story isoladamente
- Nenhuma tarefa desta lista implementa Tatuagens, Fotos, Financeiro, Estoque,
  Agendamento, Lembretes ou integração com WhatsApp/e-mail — apenas prepara `clients`
  e `client_consents` para serem referenciados por essas fases futuras (Princípio VII)
