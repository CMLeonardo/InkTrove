<p align="center">
  <img src="docs/img/logo_morcego.png" width="200" alt="Logo do InkTrove: um morcego branco sobre fundo preto">
</p>

<h1 align="center">InkTrove</h1>

<p align="center"><b>Sistema de gestão privado para um estúdio de tatuagem.</b><br>
Clientes, anamnese e consentimento num só lugar, com a base pronta para tatuagens, galeria, financeiro, estoque e aftercare.</p>

---

## O que é

O InkTrove é uma aplicação web de uso pessoal para uma tatuadora organizar o estúdio. A tatuadora é a única usuária: não há cadastro público, e o acesso é criado direto no banco.

O projeto cresce por fases. Cada fase começa com uma especificação escrita (Spec-Driven Development, com [Spec Kit](https://github.com/github/spec-kit)), e só depois vira código:

| Fase | Escopo | Status |
| --- | --- | --- |
| 01 · Autenticação e dashboard | Login, sessão segura, logout, proteção de rotas e dashboard | ✅ Pronta |
| 02 · Gestão de clientes | Cadastro, busca, edição, desativação, anamnese e consentimento | 🚧 Em andamento (`feature/clientes`) |
| Próximas | Tatuagens, galeria, financeiro, estoque e aftercare | 📋 Planejadas |

## Funcionalidades

**Acesso**
- Login com e-mail e senha. A mensagem de erro é genérica e não revela se o e-mail existe.
- Sessão em cookie HttpOnly com expiração, logout que invalida a sessão no servidor e redirecionamento para o login em qualquer rota privada.
- Bloqueio temporário depois de várias tentativas erradas.

**Clientes**
- Cadastro com só o nome completo obrigatório; nome social, nascimento, telefone, WhatsApp, e-mail, endereço e observações são opcionais.
- Lista paginada com busca.
- Ficha do cliente com edição.
- Desativar e reativar sem apagar nada: o histórico fica guardado para as próximas fases.
- **Anamnese:** alergias, medicamentos, observações de pele e de cicatrização, e outras anotações que importam antes de tatuar.
- **Consentimento:** situação do termo, data, versão aceita e observação.

**Dashboard**
- Confirma a sessão ativa e mostra cards das próximas fases do roadmap.

## Arquitetura

![Arquitetura do InkTrove: frontend Next.js, backend FastAPI e PostgreSQL no mesmo container](docs/img/arquitetura.svg)

| Camada | Tecnologia |
| --- | --- |
| Frontend | Next.js (App Router), React, TypeScript strict, Vitest + Testing Library |
| Backend | FastAPI, SQLAlchemy 2 (async) + asyncpg, Pydantic v2, Alembic |
| Segurança | Argon2id, sessão em cookie HttpOnly, validação de CSRF por Origin/Referer, limite de tentativas |
| Banco | PostgreSQL com volume Docker persistente |
| Infra | Um container com os três serviços, gerenciados pelo supervisord |
| Qualidade | pytest (unitário, integração e contrato), ruff, black, eslint, prettier |

O backend é dividido em camadas: `api/` (rotas), `services/` (regras de negócio) e `models/` (tabelas). Assim cada fase nova entra sem reestruturar o que já existe. Os contratos de entrada e saída da API ficam nos schemas Pydantic, e os erros têm um formato único.

### API

| Método | Rota | Descrição |
| --- | --- | --- |
| POST | `/api/auth/login` | Entra e cria a sessão |
| GET | `/api/auth/me` | Usuário da sessão atual |
| POST | `/api/auth/logout` | Encerra a sessão |
| POST | `/api/clients` | Cadastra um cliente |
| GET | `/api/clients?q=&page=` | Lista e busca clientes |
| GET | `/api/clients/{id}` | Ficha completa do cliente |
| PATCH | `/api/clients/{id}` | Edita os dados |
| POST | `/api/clients/{id}/deactivate` | Desativa (sem apagar) |
| POST | `/api/clients/{id}/activate` | Reativa |
| PUT | `/api/clients/{id}/anamnesis` | Salva a anamnese |
| PUT | `/api/clients/{id}/consent` | Registra o consentimento |

## Como rodar

**Pré-requisito:** Docker.

1. Copie as configurações:

   ```bash
   cp .env.example .env
   ```

2. Gere a imagem e suba o container:

   ```bash
   docker build -t inktrove -f docker/Dockerfile .
   docker run -d --name inktrove-app --env-file .env \
     -p 3000:3000 -p 8000:8000 \
     -v inktrove-pgdata:/var/lib/postgresql/data inktrove
   ```

   Confira se os três serviços subiram com `docker logs --tail 30 inktrove-app`. Procure por `postgres`, `backend` e `frontend` em `RUNNING`.

3. Aplique as migrações:

   ```bash
   docker exec -it -w /app/backend inktrove-app /app/backend/.venv/bin/alembic upgrade head
   ```

4. Crie a usuária (uma vez). Gere o hash da senha:

   ```bash
   docker exec -it inktrove-app /app/backend/.venv/bin/python -c "from argon2 import PasswordHasher; print(PasswordHasher().hash('sua-senha-forte'))"
   ```

   Depois insira no banco:

   ```sql
   INSERT INTO users (id, email, password_hash)
   VALUES (gen_random_uuid(), 'voce@exemplo.com', '<hash gerado acima>');
   ```

5. Abra **http://localhost:3000/login**.

Os dados ficam no volume `inktrove-pgdata` e sobrevivem a rebuilds do container. Só se perdem com `docker volume rm inktrove-pgdata`.

> Em produção, use `SESSION_COOKIE_NAME=__Host-inktrove_session` e `SESSION_COOKIE_SECURE=true` (exige HTTPS).

## Testes

```bash
# backend
cd backend && pip install -e ".[dev]" && pytest

# frontend
cd frontend && npm ci && npm test
```

## Estrutura

```text
InkTrove/
├── backend/
│   ├── src/
│   │   ├── api/            # rotas: auth, clients
│   │   ├── services/       # regras: sessão, senha, CSRF, limite de tentativas, clientes
│   │   ├── models/         # users, sessions, clients, client_anamnesis, client_consents
│   │   ├── schemas/        # contratos Pydantic (entrada, saída e erros)
│   │   └── dependencies/   # usuário atual e verificação de CSRF
│   ├── alembic/            # migrações
│   └── tests/              # unit, integration, contract
├── frontend/
│   └── src/
│       ├── app/            # login, dashboard, clientes (lista, novo, ficha, edição)
│       └── components/     # formulários de login, cliente e anamnese, busca, status
├── docker/                 # Dockerfile e supervisord.conf
├── specs/                  # especificações de cada fase (spec, plano, tarefas, contratos)
└── docs/                   # design system e imagens
```

## Documentação

- [Design system](docs/design-system.md): paleta preta e vinho, tipografia, componentes e uso do logo.
- [Fase 01 · autenticação e dashboard](specs/001-auth-dashboard/spec.md)
- [Fase 02 · gestão de clientes](specs/002-gestao-clientes/spec.md)
