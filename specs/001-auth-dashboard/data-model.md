# Phase 1 Data Model: MVP - Login, Autenticação e Dashboard

Deriva das entidades-chave da spec (`Usuário (Tatuador)`, `Sessão`) e das decisões de
`research.md` (armazenamento de token via hash, sliding expiration, rate limiting
transacional, revogação explícita de sessão).

## Entidade: `users`

Representa o único usuário autorizado do sistema (tatuador). Inserido manualmente no
banco — não há endpoint de criação (FR-002, sem cadastro público).

| Campo | Tipo | Constraint | Descrição |
|---|---|---|---|
| `id` | UUID | PK, default `gen_random_uuid()` | Identificador interno |
| `email` | `citext` (ou `varchar` + índice funcional `lower(email)`) | `UNIQUE NOT NULL` | Identificador de login (FR-001). Normalizado (lowercase, trim) antes de gravar e antes de comparar em toda consulta, para evitar duplicidade/ambiguidade de comparação (`tatuador@x.com` ≠ `Tatuador@X.com` na entrada, mas deve resolver para o mesmo registro) |
| `password_hash` | `varchar` | `NOT NULL` | Hash Argon2id — NUNCA armazenar texto puro (FR-003); nunca serializado em nenhum schema de saída |
| `is_active` | `boolean` | `NOT NULL`, default `true` | Permite desativar o usuário sem excluir o registro (cobre o edge case de "usuário desativado com sessão ativa" sem depender de `DELETE`); toda validação de sessão verifica `is_active = true` |
| `failed_login_attempts` | `integer` | `NOT NULL`, default `0` | Incrementado a cada falha de credencial; resetado a `0` em login bem-sucedido (FR-011). Atualizado sempre dentro de transação com `SELECT ... FOR UPDATE` (ver `plan.md` § Rate limiting transacional) |
| `locked_until` | `timestamptz` | nullable, default `NULL` | Setado para `now() + 10min` ao atingir 5 tentativas falhas consecutivas; login recusado (`429`) enquanto `now() < locked_until` (FR-011) |
| `created_at` | `timestamptz` | `NOT NULL`, default `now()` | |
| `updated_at` | `timestamptz` | `NOT NULL`, default `now()` | Atualizado em toda mudança de linha (trigger `BEFORE UPDATE` ou aplicação) |

**Validação**:
- `email` deve ser um endereço sintaticamente válido (Pydantic `EmailStr` no schema de
  entrada) e é normalizado (lowercase + trim) antes de qualquer `INSERT`/consulta —
  garante que o índice único realmente previna duplicidade semântica.
- A validação de login não deve revelar se o e-mail existe, se a conta está bloqueada
  ou se a senha estava incorreta (FR-007) — resposta `401` genérica cobre todos esses
  casos; apenas o estado "bloqueado por rate limiting" usa `429` (sem detalhar tempo
  restante).
- `password_hash` nunca é incluído em nenhum schema de resposta da API (Princípio I,
  VIII).

**Transições de estado (rate limiting, atômicas via `SELECT ... FOR UPDATE`)**:

```text
failed_login_attempts = 0, locked_until = NULL         (estado normal)
        │ login falho (linha travada via FOR UPDATE durante toda a transação)
        ▼
failed_login_attempts += 1
        │ se failed_login_attempts >= 5
        ▼
locked_until = now() + 10min                             (bloqueado)
        │ nova tentativa com now() < locked_until
        ▼
requisição recusada com 429 (contador NÃO é incrementado novamente enquanto bloqueado)
        │ nova tentativa com now() >= locked_until
        ▼
tentativa é avaliada normalmente (sucesso ou falha reinicia o ciclo acima)
        │ login bem-sucedido (a qualquer momento fora do bloqueio)
        ▼
failed_login_attempts = 0, locked_until = NULL
```

## Entidade: `sessions`

Representa o estado de autenticação ativo de um usuário logado. Múltiplas sessões
simultâneas por usuário são permitidas (não há requisito de sessão única no MVP).

| Campo | Tipo | Constraint | Descrição |
|---|---|---|---|
| `id` | UUID | PK, default `gen_random_uuid()` | Identificador interno da sessão |
| `user_id` | UUID | `NOT NULL`, FK → `users.id` `ON DELETE CASCADE` | Índice para lookup e para garantir integridade referencial (Princípio V) |
| `token_hash` | `varchar(64)` | `UNIQUE NOT NULL`, índice (`btree`) | `SHA-256(token)` em hexadecimal. O token original (gerado com `secrets.token_urlsafe(32)`) nunca é persistido — ver `plan.md` § Armazenamento do token de sessão |
| `created_at` | `timestamptz` | `NOT NULL`, default `now()` | Momento de criação da sessão (login) |
| `last_activity_at` | `timestamptz` | `NOT NULL`, default `now()` | Atualizado a cada requisição autenticada válida; base do cálculo de `expires_at` (sliding expiration) |
| `expires_at` | `timestamptz` | `NOT NULL`, default `now() + interval '2 hours'` | Recalculado como `last_activity_at + 2h` a cada requisição autenticada válida |
| `revoked_at` | `timestamptz` | nullable, default `NULL` | Setado para `now()` no logout; sessão é inválida sempre que `revoked_at IS NOT NULL`, independente de `expires_at` |

**Índices**:
- `UNIQUE` em `token_hash` (também serve como índice de lookup — toda validação de
  sessão busca por `token_hash`).
- Índice em `user_id` (lookup e cascade de FK).
- Índice em `expires_at` (consulta/limpeza periódica de sessões expiradas —
  útil para uma futura rotina de manutenção que remova linhas antigas; não há
  requisito funcional que dependa disso no MVP, mas o índice é barato e evita scan
  completo caso essa limpeza seja adicionada).

**Validação — condição completa de sessão válida**:

```text
sessão válida ⟺
    sessão existe (token_hash encontrado)
    AND revoked_at IS NULL
    AND now() < expires_at
    AND usuário existe (JOIN users ON sessions.user_id = users.id)
    AND usuário.is_active = true
```

Qualquer condição falsa resulta em `401` na API (FR-006, FR-009) e redirecionamento
para `/login` no frontend. Isso cobre explicitamente:
- sessão recém-criada → válida (todas as condições verdadeiras);
- sessão dentro da janela de 2h de atividade → válida;
- sessão exatamente/ultrapassando 2h de inatividade → inválida (`now() >= expires_at`);
- atividade recente → renova (`last_activity_at`/`expires_at` avançados a cada
  requisição válida, sliding expiration);
- sessão revogada (logout) → inválida (`revoked_at IS NOT NULL`), mesmo que
  `expires_at` ainda não tenha sido atingido;
- usuário desativado (`is_active = false`) ou removido → inválida na próxima
  verificação, cobrindo o edge case da spec.

**Transições de estado**:

```text
                    login bem-sucedido
                            │
                            ▼
                    ┌───────────────┐
                    │    ativa      │◄──┐
                    │ (sliding exp.)│   │ requisição autenticada válida
                    └───────┬───────┘   │ (renova last_activity_at/expires_at)
             logout │       └───────────┘
     (revoked_at=now)│
                     ▼                         inatividade >= 2h
              ┌─────────────┐          ┌──────────────────────┐
              │  revogada   │          │       expirada        │
              └─────────────┘          └──────────────────────┘
```

Tanto "revogada" quanto "expirada" são estados terminais equivalentes do ponto de vista
da API (`401`); a distinção existe apenas para fins de auditoria/depuração
(`revoked_at` preenchido vs. `expires_at` no passado).

**Relacionamentos**:

```text
users (1) ──── (0..N) sessions
```

`ON DELETE CASCADE` garante integridade referencial no banco (Princípio V) caso o
usuário seja removido fisicamente; o campo `is_active` cobre o caso de desativação sem
remoção física.

## Fora de escopo neste MVP

Não há entidades de negócio adicionais (Cliente, Tatuagem, Sessão de trabalho,
Financeiro, Estoque, Aftercare) — pertencem a fases futuras do roadmap e não devem ser
antecipadas (Princípio VII, constitution — Escopo do MVP e Roadmap). Também não há, por
enquanto, uma tabela dedicada de auditoria de tentativas de login/sessões (log
detalhado) — apenas os campos mínimos exigidos pelos FR/SC do MVP.
