# Phase 0 Research: Fase 02 - Gestão de Clientes

## 1. Modelagem de Anamnese e Consentimento: tabelas próprias vs. colunas embutidas

**Decision**: `Anamnese` e `Consentimento` são modeladas como tabelas próprias
(`client_anamnesis`, `client_consents`), com relação 1:1 para `clients` via
`client_id` (FK `UNIQUE NOT NULL`), em vez de colunas embutidas diretamente na
tabela `clients`.

**Rationale**:
- FR-020 exige explicitamente que o modelo de Consentimento seja projetado para
  suportar, em fases futuras, associação a uma entidade de
  atendimento/tatuagem (consentimento por tatuagem) e/ou histórico de múltiplos
  registros — sem redesenhar a entidade Cliente (Princípio V/VII).
- Com uma tabela própria, essa evolução futura (ex.: adicionar uma coluna
  `tattoo_id` nullable, ou criar uma tabela de histórico) não exige nenhuma
  migração em `clients`; apenas em `client_consents`.
- Separar Anamnese em tabela própria segue a mesma lógica de coesão (grupo de
  campos textuais opcionais, semanticamente distinto de dados pessoais/contato)
  e evita uma tabela `clients` com dezenas de colunas nullable não relacionadas
  entre si — mais alinhado à modelagem normalizada exigida pelo Princípio V.

**Alternatives considered**:
- **Colunas embutidas em `clients`**: mais simples à primeira vista, mas
  dificultaria a evolução futura exigida por FR-020 (qualquer mudança no modelo
  de consentimento exigiria migração na própria tabela `clients`, que é
  referenciada por todas as fases futuras do roadmap). Rejeitado.
- **Modelo EAV genérico (Entity-Attribute-Value) para permitir campos
  dinâmicos**: overengineering para os campos fixos e bem definidos da spec —
  rejeitado por violar o Princípio VII.

## 2. Detecção de possível duplicidade no cadastro (FR-023)

**Decision**: Antes de criar um cliente, o backend verifica se `full_name`
(normalizado: `lower(trim(...))`), `phone`, `whatsapp` ou `email`
(normalizados: `lower(trim(...))`; `phone`/`whatsapp` comparados apenas pelos
dígitos, ignorando formatação) coincidem **exatamente** com um cliente já
existente — ativo ou inativo. Em caso positivo, a API responde `409 Conflict`
com a lista de clientes potencialmente duplicados (id, nome, telefone,
WhatsApp, e-mail) e não cria o registro. O frontend exibe um alerta com essa
lista; se o usuário confirmar, a mesma requisição é reenviada com
`confirm_duplicate=true`, e o backend cria o cliente normalmente (ignorando a
verificação nessa segunda chamada).

**Rationale**:
- Atende à Regra de Negócio 4 (spec): não bloquear automaticamente, apenas
  alertar e aguardar confirmação explícita.
- Comparar contra clientes inativos também é intencional: um cliente antigo
  desativado com os mesmos dados de contato ainda é uma duplicidade relevante
  de se alertar (a alternativa de reativá-lo, em vez de criar um novo registro,
  fica a critério do usuário no momento do alerta).
- `409 Conflict` comunica corretamente, via código HTTP, que a operação não foi
  concluída por conflito com o estado atual dos dados (Princípio VIII), e o
  reenvio idempotente com `confirm_duplicate=true` evita a necessidade de um
  endpoint de "pré-checagem" separado (Princípio VII).
- Comparação exata (não aproximada/fuzzy) é o padrão mais simples que ainda
  atende ao requisito ("possível duplicidade" por coincidência de dado) sem
  introduzir bibliotecas ou algoritmos de similaridade de texto — documentado
  como refinamento não bloqueante na spec (seção "Regras de Negócio").

**Alternatives considered**:
- **Endpoint dedicado `GET /clients/check-duplicate`** chamado pelo frontend
  antes do submit: adiciona uma chamada extra e uma janela de
  corrida (TOCTOU) entre a checagem e o submit real. Rejeitado em favor do
  fluxo de confirmação embutido no próprio `POST`.
- **Correspondência aproximada (fuzzy matching / trigram similarity)**: mais
  robusta para nomes com pequenas variações de digitação, mas exigiria a
  extensão `pg_trgm` do PostgreSQL e ajuste de limiar de similaridade — não
  solicitado explicitamente e overengineering para o volume esperado
  (Princípio VII). Pode ser revisitado se a tatuadora relatar duplicidades não
  detectadas na prática.
- **Restringir a checagem apenas a clientes ativos**: rejeitado — deixaria
  passar despercebido o caso comum de um cliente antigo desativado sendo
  recadastrado do zero.

## 3. Representação do status do cliente (ativo/inativo)

**Decision**: Coluna booleana `is_active` em `clients`, seguindo exatamente o
mesmo padrão já usado em `users.is_active` (Fase 01).

**Rationale**: A spec define apenas dois estados (ativo/inativo — FR-009,
FR-010, FR-019); um booleano é suficiente e consistente com o padrão já
estabelecido no código-base. Um enum de status traria complexidade sem
benefício, já que não há (nem é esperado) um terceiro estado.

**Alternatives considered**:
- **Enum de status (`ativo`/`inativo`/outros)**: rejeitado por não haver
  nenhum terceiro estado definido na spec — overengineering (Princípio VII).

## 4. Representação do status de consentimento

**Decision**: Enum nativo do PostgreSQL (`client_consent_status`, via
SQLAlchemy `Enum`) com os valores fixos `pendente`, `aceito`, `recusado`,
`revogado` (definidos na spec, seção "Regras de Negócio" → item 2), aplicado
como constraint de banco em `client_consents.status`.

**Rationale**: Atende ao Princípio V (constraints aplicadas no nível do banco,
não apenas na aplicação) e ao FR-018 (valores fechados e válidos). Um enum
nativo do Postgres garante que nenhum valor fora da lista seja gravado, mesmo
por um caminho que não passe pela validação Pydantic (ex.: script manual).

**Alternatives considered**:
- **`varchar` + `CHECK constraint`**: funcionalmente equivalente; rejeitado
  apenas por preferência — o enum nativo é auto-documentado no schema do
  banco. Não há incompatibilidade técnica entre as duas opções.

## 5. Busca por nome/telefone/e-mail (parcial, case-insensitive)

**Decision**: Usar `ILIKE '%termo%'` do PostgreSQL diretamente nas colunas
`full_name`, `phone`, `whatsapp`, `email` (com `OR` entre elas), sem extensão
adicional (`citext`, `pg_trgm`) e sem view/coluna materializada de busca.

**Rationale**: Atende à Regra de Negócio 5 (correspondência parcial,
case-insensitive) com o recurso mais simples disponível nativamente no
PostgreSQL. Dado o volume esperado (single-user, algumas centenas de clientes
— constitution, seção Escopo do MVP), uma busca `ILIKE` sem índice
especializado é suficiente para atender SC-005 (<10s) sem necessidade de
infraestrutura de busca adicional (Princípio VII). Índices `btree` padrão nas
mesmas colunas (já necessários para outras consultas, como filtro por
`is_active`) continuam existindo, mesmo sabendo que não aceleram um `ILIKE`
com curinga à esquerda — trade-off aceito conscientemente dado o volume atual.

**Alternatives considered**:
- **Extensão `pg_trgm` + índice GIN/GiST para acelerar `ILIKE`**: melhoraria a
  performance em volumes muito maiores, mas é infraestrutura extra
  desnecessária na escala atual do MVP. Rejeitado por Princípio VII; pode ser
  revisitado se o volume de clientes crescer significativamente.
- **Tipo `citext`**: resolveria case-insensitivity em comparações de
  igualdade, mas não substitui `ILIKE` para correspondência parcial —
  rejeitado por não agregar valor sobre a solução escolhida.

## 6. Paginação da listagem de clientes

**Decision**: `GET /api/clients` aceita `page` (padrão `1`) e `page_size`
(padrão `20`, máximo `100`), retornando `{ items, total, page, page_size }`.

**Rationale**: A spec assume paginação seguindo os padrões de UX já
estabelecidos no sistema (ver `spec.md` § Assumptions), sem especificar um
número exato de itens por página; 20 é um valor comum para listagens
administrativas e evita carregar a base inteira a cada requisição, mesmo em
baixo volume.

**Alternatives considered**:
- **Sem paginação (retornar todos os clientes)**: aceitável na escala atual,
  mas cria uma migração futura desnecessária quando a base crescer; paginar
  desde já é uma escolha de baixo custo (Princípio VII não proíbe robustez
  barata, apenas overengineering).

## 7. Ações de ativação/desativação/reativação como sub-recursos explícitos

**Decision**: `POST /api/clients/{id}/deactivate` e
`POST /api/clients/{id}/activate` como rotas de ação dedicadas, em vez de um
único `PATCH /api/clients/{id}` genérico que aceitaria um campo `is_active`.

**Rationale**: Mantém consistência com o padrão de ações explícitas já
estabelecido em `/api/auth/login` e `/api/auth/logout` (Fase 01); torna a
intenção de cada chamada auto-explicativa nos logs/contratos e evita que um
`PATCH` de edição de dados cadastrais altere acidentalmente o status do
cliente.

**Alternatives considered**:
- **`PATCH /api/clients/{id}` com campo `is_active` opcional**: mais genérico,
  mas mistura duas responsabilidades (edição de dados vs. mudança de status)
  no mesmo endpoint — rejeitado por clareza de contrato (Princípio VIII).

## 8. Reuso da autenticação e proteção CSRF da Fase 01

**Decision**: Todas as rotas de clientes usam as dependencies já existentes:
`get_current_user`/`get_current_session` (autenticação — FR-015) em todas as
rotas, e `verify_csrf` em todas as rotas mutáveis (`POST`, `PATCH`). Nenhum
mecanismo novo de autenticação, sessão ou CSRF é criado.

**Rationale**: FR-015 exige reaproveitar o mecanismo de sessão da Fase 01;
as dependencies já são genéricas (não acopladas a nenhuma rota específica de
auth) e cobrem exatamente os requisitos desta feature sem nenhuma alteração.

**Alternatives considered**: Nenhuma — decisão direta a partir de FR-015 e do
código já existente.

## 9. Dependências e versões

**Decision**: Reaproveitar integralmente a stack já fixada em
`specs/001-auth-dashboard/plan.md` (Python 3.12, FastAPI, SQLAlchemy 2.x async
+ `asyncpg`, Alembic, Pydantic v2, Next.js 14+ App Router, React 18,
TypeScript 5.x strict). Nenhuma dependência nova é introduzida por esta
feature (nenhuma biblioteca de busca fuzzy, nenhuma infraestrutura adicional).

**Rationale**: A stack é normativa (constitution, NON-NEGOTIABLE) e já
comporta integralmente os requisitos desta feature (ver decisões 1–8 acima).

**Alternatives considered**: Nenhuma.

## Status

Todos os itens do Technical Context foram resolvidos a partir da spec
(`002-gestao-clientes/spec.md`, já sem `[NEEDS CLARIFICATION]` pendente após a
rodada de esclarecimentos de 2026-09-22) e da constitution. Nenhuma pergunta
pendente para o usuário.
