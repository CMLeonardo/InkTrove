# Phase 1 Data Model: Fase 02 - Gestão de Clientes

Deriva das entidades-chave da spec (`Cliente`, `Anamnese`, `Consentimento`,
`Observação Geral`) e das decisões de `research.md` (tabelas próprias para
Anamnese/Consentimento, status booleano do cliente, enum nativo do status de
consentimento, verificação de duplicidade exata).

## Entidade: `clients`

Representa uma pessoa atendida (ou a ser atendida) pela tatuadora. Cadastrada
pelo único usuário autenticado do sistema (FR-001, FR-015).

| Campo | Tipo | Constraint | Descrição |
|---|---|---|---|
| `id` | UUID | PK, default `gen_random_uuid()` | Identificador interno, estável, apto a ser referenciado por entidades de fases futuras (FR-020) |
| `full_name` | `varchar` | `NOT NULL` | Nome completo — único campo obrigatório do cadastro (FR-001) |
| `social_name` | `varchar` | nullable | Nome social/apelido |
| `birth_date` | `date` | nullable | Data de nascimento |
| `phone` | `varchar` | nullable | Telefone |
| `whatsapp` | `varchar` | nullable | WhatsApp (apenas dado de contato — sem integração, FR fora de escopo) |
| `email` | `varchar` | nullable | E-mail (validado como endereço sintaticamente válido quando informado) |
| `address` | `varchar` | nullable | Endereço |
| `city` | `varchar` | nullable | Cidade |
| `state` | `varchar(2)` | nullable | Estado (UF) |
| `general_notes` | `text` | nullable | Observações gerais em texto livre (FR-013) |
| `is_active` | `boolean` | `NOT NULL`, default `true` | Status ativo/inativo (FR-009, FR-010, FR-019). Mesmo padrão já usado em `users.is_active` |
| `created_at` | `timestamptz` | `NOT NULL`, default `now()` | Data/hora de cadastro, exibida na listagem (FR-021) |
| `updated_at` | `timestamptz` | `NOT NULL`, default `now()` | Atualizado em toda mudança de linha (inclui ativar/desativar) |

**Validação**:
- `full_name`: obrigatório, não pode ser vazio/apenas espaços (FR-001).
- `email`, quando informado: endereço sintaticamente válido (Pydantic
  `EmailStr`), sem exigência de unicidade (FR-024).
- `state`, quando informado: 2 letras maiúsculas correspondentes a uma UF
  brasileira válida.
- `birth_date`, quando informado: data válida, não futura.
- Nenhum campo além de `full_name` é obrigatório (FR-001, Regras de Negócio
  item 1).
- Nenhuma restrição `UNIQUE` sobre `full_name`, `phone`, `whatsapp` ou `email`
  (FR-024) — duplicidade é permitida e apenas sinalizada como alerta não
  bloqueante no momento do cadastro (FR-023, ver `research.md` item 2).

**Índices**:
- Índice `btree` em `is_active` (todo `SELECT` de listagem/busca filtra por
  esse campo por padrão — FR-004, FR-005).
- Índices `btree` em `full_name`, `phone`, `whatsapp`, `email` (usados pela
  busca via `ILIKE`, com a limitação documentada em `research.md` item 5, e
  também pela verificação de duplicidade exata do FR-023).

**Transições de estado (`is_active`)**:

```text
                cadastro (POST /clients)
                          │
                          ▼
                    ┌───────────┐
                    │   ativo   │
                    └─────┬─────┘
             desativar    │      ▲  reativar
    (POST .../deactivate) │      │  (POST .../activate)
                          ▼      │
                    ┌───────────┐
                    │  inativo  │
                    └───────────┘
```

Nenhuma dessas transições apaga ou altera qualquer outro campo do cliente, de
`client_anamnesis` ou de `client_consents` (FR-009, FR-019, SC-007). Ambas as
transições são idempotentes: desativar um cliente já inativo, ou reativar um
cliente já ativo, mantém o estado atual sem erro (spec § Edge Cases).

## Entidade: `client_anamnesis`

Informações de saúde relatadas pelo cliente/observadas pela tatuadora,
associadas a um cliente (FR-011). Relação 1:1 com `clients` — um único
registro por cliente, criado/atualizado via *upsert* (não há histórico de
versões nesta fase).

| Campo | Tipo | Constraint | Descrição |
|---|---|---|---|
| `id` | UUID | PK, default `gen_random_uuid()` | Identificador interno |
| `client_id` | UUID | `UNIQUE NOT NULL`, FK → `clients.id` `ON DELETE RESTRICT` | Garante a relação 1:1 e a integridade referencial (Princípio V); `RESTRICT` em vez de `CASCADE` porque esta feature nunca exclui clientes fisicamente — um `DELETE` direto no banco só é permitido depois de remover explicitamente os registros de anamnese associados |
| `allergies` | `text` | nullable | Alergias informadas pelo cliente |
| `skin_notes` | `text` | nullable | Informações relevantes sobre pele |
| `healing_notes` | `text` | nullable | Informações relevantes sobre cicatrização |
| `medications` | `text` | nullable | Medicamentos informados pelo cliente |
| `other_notes` | `text` | nullable | Outras observações relevantes para o atendimento |
| `created_at` | `timestamptz` | `NOT NULL`, default `now()` | |
| `updated_at` | `timestamptz` | `NOT NULL`, default `now()` | |

**Validação**:
- Todos os campos são individualmente opcionais (FR-014).
- Armazenados exatamente como informados — o sistema NÃO interpreta,
  diagnostica ou classifica o conteúdo (FR-011, spec § Regras de Negócio item
  6). Nenhuma validação de conteúdo além de limites de tamanho razoáveis.

## Entidade: `client_consents`

Estado **atual** do consentimento do cliente para o atendimento (FR-012).
Relação 1:1 com `clients` nesta fase — um único registro por cliente, via
*upsert*; sem histórico de versões anteriores (spec § Regras de Negócio item
2). Tabela própria (em vez de colunas em `clients`) para permitir, em fases
futuras, associação a uma entidade de atendimento/tatuagem e/ou histórico de
múltiplos consentimentos sem redesenhar `clients` (FR-020; ver `research.md`
item 1).

| Campo | Tipo | Constraint | Descrição |
|---|---|---|---|
| `id` | UUID | PK, default `gen_random_uuid()` | Identificador interno |
| `client_id` | UUID | `UNIQUE NOT NULL`, FK → `clients.id` `ON DELETE RESTRICT` | Garante a relação 1:1 atual e a integridade referencial (Princípio V); mesma razão de `RESTRICT` em vez de `CASCADE` descrita em `client_anamnesis` |
| `status` | enum (`pendente`, `aceito`, `recusado`, `revogado`) | `NOT NULL`, default `pendente` | Estados definidos em `spec.md` § Regras de Negócio item 2 (FR-018) |
| `consented_at` | `timestamptz` | nullable | Data/hora do consentimento (quando aplicável ao status) |
| `term_version` | `varchar` | nullable | Versão do termo, quando aplicável |
| `note` | `text` | nullable | Observação |
| `created_at` | `timestamptz` | `NOT NULL`, default `now()` | |
| `updated_at` | `timestamptz` | `NOT NULL`, default `now()` | Toda atualização (upsert) avança este campo |

**Validação**:
- `status` DEVE ser um dos 4 valores definidos — qualquer outro valor é
  rejeitado tanto pelo schema Pydantic quanto pelo enum nativo do PostgreSQL
  (defesa em profundidade, Princípio V).
- Todos os demais campos são individualmente opcionais (FR-014).

## Fora de escopo neste modelo

- Nenhuma tabela de tatuagem, sessão, financeiro, foto ou lembrete é criada
  nesta feature — apenas `clients.id` e o desenho de `client_consents` estão
  preparados para serem referenciados por essas entidades futuras, sem que
  elas existam ainda (Princípio VII).
- Nenhuma tabela de histórico de consentimentos (`client_consent_history` ou
  similar) é criada nesta fase — apenas o registro atual, conforme decisão
  explícita da spec.
- Nenhuma tabela/coluna de auditoria de desativação/reativação (quem, quando,
  quantas vezes) — apenas o estado atual `is_active` é mantido, consistente
  com o nível de detalhe já adotado em `users`/`sessions` na Fase 01.

## Relacionamentos

```text
clients (1) ──── (0..1) client_anamnesis
clients (1) ──── (0..1) client_consents
```

`ON DELETE RESTRICT` em ambas as FKs impede que um cliente com anamnese ou
consentimento registrados seja removido fisicamente do banco sem que esses
registros sejam tratados primeiro — reforça que a própria feature nunca
executa exclusão física (apenas `is_active`, FR-009) e evita que dados de
saúde/consentimento sejam apagados silenciosamente como efeito colateral de
uma exclusão administrativa fora do fluxo normal da aplicação.
