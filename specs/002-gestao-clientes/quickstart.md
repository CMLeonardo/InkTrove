# Quickstart: Fase 02 - Gestão de Clientes

Guia para validar, de ponta a ponta, que a feature 002 atende às acceptance
scenarios da [spec.md](./spec.md). Referências de contrato em
[contracts/clients-api.yaml](./contracts/clients-api.yaml) e de modelo em
[data-model.md](./data-model.md). Pressupõe o ambiente da Spec 001 já
configurado (ver [../001-auth-dashboard/quickstart.md](../001-auth-dashboard/quickstart.md)
para variáveis de ambiente e subida do container).

## Pré-requisitos

- Ambiente da Spec 001 rodando (container único com Next.js + FastAPI +
  PostgreSQL) e um usuário autenticado (login realizado — FR-015).
- Migrations desta feature aplicadas:
  ```bash
  alembic upgrade head
  ```
- Uma sessão de cookie válida (via login) para autenticar as chamadas de API
  abaixo — todos os exemplos assumem `-b cookies.txt` do `curl` reaproveitando
  o cookie obtido em `POST /api/auth/login`.

## Validação dos cenários de aceitação

### US1 — Cadastro de novo cliente (P1)

1. Acessar `http://localhost:3000/clientes/novo` (ou `POST /api/clients` com
   apenas `full_name`) → esperar criação com `is_active=true` e `created_at`
   preenchido (Acceptance Scenario 1; FR-001, FR-021).
2. Submeter o formulário sem nome completo, ou com e-mail malformado → esperar
   erro de validação estruturado, sem criação (Acceptance Scenario 2; FR-002,
   FR-016).
3. Sem sessão autenticada, chamar `POST /api/clients` → esperar `401`
   (Acceptance Scenario 3; FR-015).
4. Cadastrar um cliente e, em seguida, tentar cadastrar outro com o mesmo
   `full_name` (ou `phone`/`email`) → esperar `409` com a lista de possíveis
   duplicados, sem criar o segundo registro (Acceptance Scenario 4; FR-023).
5. Reenviar a mesma requisição com `confirm_duplicate: true` → esperar `201`,
   criando o cliente normalmente (Acceptance Scenario 5).

### US2 — Listagem e pesquisa de clientes ativos (P2)

1. Cadastrar 2–3 clientes com nomes/telefones/e-mails distintos → `GET
   /api/clients` deve retornar todos, com nome, telefone/WhatsApp, e-mail,
   `created_at` e `is_active` (Acceptance Scenario 1; FR-003).
2. Desativar um desses clientes (`POST /api/clients/{id}/deactivate`) → `GET
   /api/clients` não deve mais incluí-lo (Acceptance Scenario 2; FR-004,
   FR-010).
3. Pesquisar com `?q=` usando um trecho parcial, em caixa diferente da
   cadastrada (ex.: cliente "Ana Souza", pesquisar `q=ana sou`), de nome,
   telefone ou e-mail de um cliente ativo → esperar esse cliente no resultado
   (Acceptance Scenario 3; FR-005).
4. Pesquisar com um termo sem correspondência → esperar lista vazia, sem erro
   (Acceptance Scenario 4).
5. Pesquisar com `q` vazio/ausente → esperar a listagem padrão completa de
   ativos (Acceptance Scenario 5).

### US3 — Visualização da ficha completa do cliente (P2)

1. Abrir `GET /api/clients/{id}` de um cliente recém-cadastrado (sem
   anamnese/consentimento preenchidos ainda) → esperar todos os campos
   presentes na resposta, com `anamnesis`/`consent` nulos ou vazios
   (Acceptance Scenario 1; FR-006).
2. Desativar um cliente e acessar `GET /api/clients/{id}` diretamente →
   esperar `200` com `is_active=false`, sem bloqueio de acesso (Acceptance
   Scenario 2; FR-007).
3. Chamar `GET /api/clients/{uuid-inexistente}` → esperar `404` estruturado,
   sem stack trace (Acceptance Scenario 3; FR-022).

### US4 — Registro de anamnese, consentimento e observações (P3)

1. `PUT /api/clients/{id}/anamnesis` preenchendo apenas `allergies` → `GET
   /api/clients/{id}` deve refletir esse campo, com os demais nulos
   (Acceptance Scenario 1; FR-011, FR-014).
2. `PUT /api/clients/{id}/consent` com `status: "aceito"` e `consented_at` →
   a ficha deve refletir esse estado atual (Acceptance Scenario 2; FR-012,
   FR-018).
3. Repetir o `PUT` de anamnese/consentimento com valores diferentes → a ficha
   deve mostrar apenas os valores mais recentes (sem histórico nesta fase —
   Acceptance Scenario 3).
4. Enviar `status` fora de `pendente/aceito/recusado/revogado` → esperar `422`
   estruturado (Acceptance Scenario 4; FR-018).

### US5 — Edição dos dados cadastrais do cliente (P4)

1. `PATCH /api/clients/{id}` alterando `phone` → `GET /api/clients/{id}` e
   `GET /api/clients` devem refletir o novo valor (Acceptance Scenario 1;
   FR-008).
2. `PATCH /api/clients/{id}` com `email` malformado → esperar `422`, sem
   alterar os dados existentes (Acceptance Scenario 2; FR-002, FR-016).

### US6 — Desativação e reativação de cliente (P5)

1. `POST /api/clients/{id}/deactivate` em um cliente ativo → `is_active`
   passa a `false`; nenhum outro campo muda (Acceptance Scenario 1; FR-009).
2. `GET /api/clients` não deve mais incluir esse cliente (Acceptance Scenario
   2; FR-010).
3. `GET /api/clients/{id}` continua retornando todos os dados intactos
   (Acceptance Scenario 3; FR-007).
4. `POST /api/clients/{id}/activate` → `is_active` volta a `true`, dados
   inalterados, e o cliente volta a aparecer em `GET /api/clients`
   (Acceptance Scenario 4; FR-019).

### Edge cases

- `POST /api/clients/{id}/deactivate` em um cliente já inativo → `200`
  idempotente, sem erro.
- `POST /api/clients/{id}/activate` em um cliente já ativo → `200`
  idempotente, sem erro.
- `PATCH /api/clients/{id}` em um cliente inativo → permitido normalmente
  (FR-008).
- Qualquer rota de clientes chamada com um `clientId` inexistente → `404`
  estruturado (FR-022).
- Qualquer rota de clientes chamada sem cookie de sessão válido → `401`
  (FR-015).
- Cadastrar dois clientes com o mesmo `full_name` **sem** que `phone`,
  `whatsapp` ou `email` coincidam → não deve gerar alerta de duplicidade a
  menos que o próprio nome coincida exatamente (após normalização) — validar
  que apenas os campos definidos em FR-023 disparam o alerta.

## Testes automatizados

```bash
# Backend
cd backend
pytest tests/unit tests/integration tests/contract -v

# Frontend
cd frontend
npm run test
```

Critério de conclusão (Princípio VI): todos os testes acima devem passar,
incluindo os testes específicos de regra de negócio de clientes (duplicidade,
status ativo/inativo, upsert de anamnese/consentimento) antes de considerar a
feature 002 concluída.

## Verificações de segurança e privacidade manuais

- Confirmar que nenhuma resposta de `GET /api/clients`, `GET
  /api/clients/{id}` ou qualquer outra rota desta feature é acessível sem
  sessão válida (SC-003).
- Confirmar que uma resposta de erro forçada (ex.: banco indisponível) não
  expõe stack trace nem detalhes internos (SC-004), reaproveitando o mesmo
  handler global de exceções da Spec 001.
- Confirmar, inspecionando `client_anamnesis`/`client_consents` no banco, que
  os dados sensíveis (anamnese) não aparecem em nenhum log da aplicação.
