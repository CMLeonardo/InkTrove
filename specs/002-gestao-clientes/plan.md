# Implementation Plan: Fase 02 - Gestão de Clientes

**Branch**: `002-gestao-clientes` | **Date**: 2026-09-25 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/002-gestao-clientes/spec.md`

## Summary

Entregar o módulo de Clientes do InkTrove: cadastro (apenas nome completo
obrigatório), listagem paginada e pesquisa (parcial, case-insensitive) de
clientes ativos, ficha completa, edição de dados pessoais/contato, anamnese e
consentimento (registro único "atual", sem histórico nesta fase) e
observações gerais, além de desativação/reativação explícitas que preservam
integralmente o histórico do cliente. Abordagem técnica: reaproveitar
integralmente a autenticação por sessão, o middleware CSRF e o formato
estruturado de erro já entregues na Fase 01 (nenhuma infraestrutura nova);
modelar Anamnese e Consentimento como tabelas próprias (1:1 com `clients`)
para que o Consentimento possa, em fases futuras, ser associado a uma entidade
de atendimento/tatuagem sem redesenhar `clients` (FR-020); detectar possível
duplicidade de cadastro por correspondência exata (nome/telefone/WhatsApp/
e-mail) e resolver via fluxo de confirmação explícita (`409` +
`confirm_duplicate=true`), nunca bloqueando automaticamente (FR-023).

## Technical Context

**Language/Version**: Python 3.12 (backend), TypeScript 5.x em modo strict
(frontend, Next.js 14+ com App Router) — reaproveitado integralmente da Fase
01, nenhuma versão nova introduzida.

**Primary Dependencies**: FastAPI, SQLAlchemy 2.x (async, driver `asyncpg`),
Alembic (migrations), Pydantic v2 (schemas/contratos), Next.js + React 18 —
todas já presentes em `backend/pyproject.toml` e `frontend/package.json`
(Fase 01); nenhuma dependência nova é adicionada por esta feature (ver
`research.md` item 9).

**Storage**: PostgreSQL (tabelas novas `clients`, `client_anamnesis`,
`client_consents`, migrations via Alembic — ver `data-model.md`).

**Testing**: `pytest` + `pytest-asyncio` + `httpx` (unit e integração de
backend, incluindo regras de negócio de clientes: duplicidade, status
ativo/inativo, upsert de anamnese/consentimento, busca); Vitest + React
Testing Library (componentes de frontend) — mesmas ferramentas da Fase 01.

**Target Platform**: Docker Desktop, container único com Next.js + FastAPI +
PostgreSQL gerenciados por `supervisord`, ambiente de desenvolvimento local —
sem mudança de infraestrutura em relação à Fase 01.

**Project Type**: Web application (frontend Next.js + backend FastAPI
desacoplados via HTTP, conforme Princípio III) — mesma estrutura da Fase 01.

**Performance Goals**: Cadastro completo em menos de 1 minuto (SC-001);
localizar um cliente por pesquisa em menos de 10 segundos (SC-005) — metas
percebidas pelo usuário, não SLAs de API; volume esperado (algumas centenas de
clientes, single-user) não exige otimização de busca além de `ILIKE` nativo
(ver `research.md` item 5).

**Constraints**:

- Todas as rotas de clientes exigem sessão válida, reaproveitando
  `get_current_user`/`get_current_session` da Fase 01 (FR-015); nenhuma nova
  forma de autenticação é criada.
- Rotas mutáveis (`POST /clients`, `PATCH /clients/{id}`, `POST
  .../deactivate`, `POST .../activate`, `PUT .../anamnesis`, `PUT
  .../consent`) reaproveitam a dependency `verify_csrf` já existente.
- Nenhuma exclusão física (`DELETE`) de cliente é implementada — apenas
  `is_active` (FR-009, spec § Fora de Escopo).
- Verificação de duplicidade (FR-023) nunca bloqueia automaticamente — apenas
  responde `409` com a lista de possíveis duplicados, resolvida por reenvio
  com `confirm_duplicate=true` (ver `research.md` item 2).
- Nenhuma restrição `UNIQUE` sobre `full_name`, `phone`, `whatsapp` ou `email`
  (FR-024).
- Campos de anamnese são armazenados como texto opaco — nenhuma lógica de
  interpretação, diagnóstico ou classificação é implementada (FR-011).
- Todas as respostas de erro reaproveitam o schema `ErrorResponse` e o
  handler global de exceções já existentes (`backend/src/main.py`,
  `backend/src/schemas/errors.py`) — nenhum stack trace exposto (FR-016).
- `client_id` é estável (UUID) e nenhuma migração desta feature impede que
  fases futuras (Tatuagem, Sessão, Financeiro, Foto, Lembrete) o referenciem
  (FR-020).

**Scale/Scope**: Single-user (mesmo usuário único da Fase 01); escopo
estritamente limitado a cadastro, listagem/busca, ficha, edição, anamnese,
consentimento, observações e desativação/reativação de clientes — nenhuma
funcionalidade de Tatuagens, Financeiro, Galeria, Estoque ou Aftercare (spec §
Fora de Escopo).

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Princípio | Avaliação | Como o plano atende |
|---|---|---|
| I. Segurança e Privacidade por Design | PASS | Todas as rotas exigem sessão válida (401 sem sessão); dados de anamnese (saúde) e consentimento tratados como dados sensíveis — nunca logados, nunca interpretados automaticamente; validação obrigatória no backend (Pydantic) independente do frontend; SQLAlchemy ORM em todas as queries (sem SQL concatenado); stack traces nunca expostos (handler global reaproveitado); secrets/config continuam via `.env` não versionado (nenhum novo secret introduzido) |
| II. Especificação Antes da Implementação | PASS | Plano deriva diretamente de `spec.md` (002-gestao-clientes), já validado e sem `[NEEDS CLARIFICATION]` pendente após a rodada de esclarecimentos de 2026-09-22 |
| III. Separação de Responsabilidades | PASS | Frontend Next.js consome exclusivamente `lib/api-client.ts` (HTTP); nenhuma regra de negócio (validação, duplicidade, status, upsert de anamnese/consentimento) reside no frontend — tudo em `backend/src/services/client_service.py` |
| IV. Qualidade e Consistência de Código | PASS | Backend com type hints + PEP 8 (ruff/black, mesma config de `pyproject.toml`); frontend TypeScript strict, sem `any`, eslint/prettier (mesma config da Fase 01) |
| V. Integridade de Dados | PASS | PostgreSQL; migrations Alembic obrigatórias para `clients`, `client_anamnesis`, `client_consents`; FKs `ON DELETE CASCADE` com constraint no banco; `client_id` `UNIQUE NOT NULL` em ambas as tabelas 1:1; enum nativo do Postgres para `client_consents.status` (constraint no banco, não apenas na aplicação); modelagem normalizada — Anamnese e Consentimento em tabelas próprias em vez de colunas embutidas (ver `research.md` item 1) |
| VI. Disciplina de Testes | PASS | Testes de unidade para regras de negócio (`client_service`: duplicidade, ativação/desativação idempotente, upsert de anamnese/consentimento, normalização de busca); testes de integração para todos os endpoints de `contracts/clients-api.yaml`, incluindo 401/403/404/409/422 |
| VII. Simplicidade Incremental | PASS | Nenhuma infraestrutura nova (sem Redis, sem extensão `pg_trgm`/`citext`, sem fila); duplicidade resolvida com uma única verificação exata + flag de confirmação, sem endpoint de pré-checagem separado; status do cliente como booleano simples (mesmo padrão de `users.is_active`); nenhuma entidade de fases futuras (Tatuagem, Financeiro, etc.) antecipada — apenas `client_id` e o desenho de `client_consents` preparados para referência futura (FR-020), sem implementá-la |
| VIII. Contratos de API Explícitos e Previsíveis | PASS | Contratos definidos em `contracts/clients-api.yaml` (OpenAPI) com schemas Pydantic de request/response dedicados; erros no mesmo formato estruturado único (`ErrorResponse`); códigos HTTP corretos (`201` criação, `200` leitura/atualização/ação, `404` não encontrado, `409` conflito de duplicidade, `422` validação, `401`/`403` autenticação/CSRF); endpoints nunca retornam modelos ORM diretamente — sempre via `ClientDetailResponse`/`ClientListItem`/etc. |

Nenhuma violação identificada. `Complexity Tracking` não é necessário — as
duas tabelas adicionais (`client_anamnesis`, `client_consents`) em vez de
colunas embutidas são uma decisão de modelagem normal (Princípio V),
diretamente justificada por um requisito explícito da spec (FR-020), não uma
complexidade acidental.

## Project Structure

### Documentation (this feature)

```text
specs/002-gestao-clientes/
├── plan.md               # This file (/speckit-plan command output)
├── research.md           # Phase 0 output (/speckit-plan command)
├── data-model.md         # Phase 1 output (/speckit-plan command)
├── quickstart.md         # Phase 1 output (/speckit-plan command)
├── contracts/            # Phase 1 output (/speckit-plan command)
│   └── clients-api.yaml
└── tasks.md              # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   │   ├── client.py              # SQLAlchemy model: clients (is_active, full_name obrigatório)
│   │   ├── client_anamnesis.py    # SQLAlchemy model: client_anamnesis (1:1 via client_id UNIQUE)
│   │   └── client_consent.py      # SQLAlchemy model: client_consents (1:1 via client_id UNIQUE, enum status)
│   ├── schemas/
│   │   └── client.py              # ClientCreateRequest/UpdateRequest, ClientListItem/Page,
│   │                               # ClientDetailResponse, DuplicateWarningResponse,
│   │                               # AnamnesisRequest/Response, ConsentRequest/Response
│   ├── services/
│   │   └── client_service.py      # CRUD, busca (ILIKE), verificacao de duplicidade (FR-023),
│   │                               # ativar/desativar (idempotente), upsert de anamnese/consentimento
│   ├── api/
│   │   └── clients.py             # Rotas /api/clients (ver contracts/clients-api.yaml)
│   └── dependencies/               # Reaproveitado sem alteracao (get_current_user, verify_csrf)
├── alembic/
│   └── versions/
│       └── 0002_create_clients_tables.py  # clients, client_anamnesis, client_consents
└── tests/
    ├── unit/
    │   └── test_client_service.py        # duplicidade, idempotencia de status, upsert, normalizacao de busca
    ├── integration/
    │   └── test_clients_api.py           # todos os endpoints de contracts/clients-api.yaml,
    │                                       # incluindo 401/403/404/409/422
    └── contract/
        └── test_clients_contracts.py

frontend/
├── src/
│   ├── app/
│   │   └── clientes/
│   │       ├── page.tsx            # Listagem + pesquisa (US2)
│   │       ├── novo/
│   │       │   └── page.tsx        # Cadastro (US1), inclui DuplicateWarningDialog
│   │       └── [id]/
│   │           ├── page.tsx        # Ficha completa (US3): dados, anamnese, consentimento,
│   │           │                    # observacoes, acoes de desativar/reativar (US6)
│   │           └── editar/
│   │               └── page.tsx    # Edicao de dados pessoais/contato (US5)
│   ├── components/
│   │   └── clients/
│   │       ├── ClientForm.tsx           # Formulario compartilhado cadastro/edicao
│   │       ├── ClientTable.tsx          # Tabela da listagem
│   │       ├── ClientSearchInput.tsx
│   │       ├── ClientStatusBadge.tsx
│   │       ├── DuplicateWarningDialog.tsx  # Alerta nao-bloqueante (US1 cenarios 4/5)
│   │       ├── AnamnesisForm.tsx           # US4
│   │       ├── ConsentForm.tsx             # US4
│   │       └── ClientStatusActions.tsx     # Botoes desativar/reativar (US6)
│   ├── lib/
│   │   └── api-client.ts          # Estendido com createClient, listClients, getClient,
│   │                                # updateClient, deactivateClient, activateClient,
│   │                                # upsertClientAnamnesis, upsertClientConsent
│   └── middleware.ts               # PROTECTED_PATHS estendido com '/clientes'
└── tests/
    └── unit/
        └── ClientForm.test.tsx
```

Nenhum diretório novo além do já estabelecido pela Fase 01 (`backend/`,
`frontend/`, `docker/`) — apenas novos arquivos dentro das camadas já
existentes (models → services → api no backend; app/components/lib no
frontend), seguindo o mesmo padrão de organização.

**Structure Decision**: Mesma Web application desacoplada da Fase 01 (Opção
2) — nenhuma mudança estrutural. A rota do frontend usa o termo em português
`/clientes` (consistente com o rótulo do card já existente no dashboard —
`RoadmapCard title="Clientes"` — e com o restante da UI, que é inteiramente
em português), enquanto identificadores de código (tabelas, colunas, arquivos)
seguem o inglês já estabelecido em `users`/`sessions` na Fase 01, mantendo
convenção única de nomenclatura de código em todo o backend.

## Complexity Tracking

*Nenhuma violação da Constitution Check — seção não aplicável.*
