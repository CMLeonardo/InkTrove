# Quickstart: MVP - Login, Autenticação e Dashboard

Guia para validar, de ponta a ponta, que a feature 001 atende às acceptance scenarios
da [spec.md](./spec.md). Referências de contrato em
[contracts/auth-api.yaml](./contracts/auth-api.yaml) e de modelo em
[data-model.md](./data-model.md).

## Pré-requisitos

- Docker Desktop instalado e em execução.
- Arquivo `.env` na raiz do projeto (não versionado) com, no mínimo:
  ```env
  DATABASE_URL=postgresql+asyncpg://inktrove:inktrove@localhost:5432/inktrove

  # Desenvolvimento local roda sobre HTTP simples (sem TLS): Secure=false é
  # obrigatório para o browser aceitar o cookie, e por isso o prefixo __Host-
  # NÃO pode ser usado aqui (o navegador exige Secure=true para esse prefixo).
  # Em produção, usar SESSION_COOKIE_NAME=__Host-inktrove_session e
  # SESSION_COOKIE_SECURE=true — ver plan.md § Cookie de sessão.
  SESSION_COOKIE_NAME=inktrove_session
  SESSION_COOKIE_SECURE=false
  SESSION_COOKIE_SAMESITE=Lax
  SESSION_TTL_MINUTES=120

  LOGIN_MAX_ATTEMPTS=5
  LOGIN_LOCKOUT_MINUTES=10

  # Também usado na validação CSRF de Origin/Referer (plan.md § Proteção CSRF)
  FRONTEND_ORIGIN=http://localhost:3000
  ```

## Setup

1. Build e subir o container único (Next.js + FastAPI + PostgreSQL via supervisord):
   ```bash
   docker build -t inktrove-mvp -f docker/Dockerfile .
   docker run --env-file .env -p 3000:3000 -p 8000:8000 -v inktrove-pgdata:/var/lib/postgresql/data inktrove-mvp
   ```
2. Rodar as migrations (dentro do container, ou via `docker exec`):
   ```bash
   alembic upgrade head
   ```
3. Inserir o único usuário autorizado manualmente no banco (não há endpoint de
   cadastro — FR-002). Gerar o hash Argon2id e inserir via `psql`:
   ```bash
   python -c "from argon2 import PasswordHasher; print(PasswordHasher().hash('senha-forte-aqui'))"
   ```
   ```sql
   INSERT INTO users (id, email, password_hash)
   VALUES (gen_random_uuid(), 'tatuador@inktrove.local', '<hash gerado acima>');
   ```

## Validação dos cenários de aceitação

### US1 — Login com e-mail e senha (P1)

1. Acessar `http://localhost:3000/login`.
2. Informar as credenciais válidas cadastradas no passo de Setup → esperar redirect
   para `/dashboard` (Acceptance Scenario 1).
3. Fazer logout (ou limpar cookies) e repetir com senha incorreta → esperar mensagem de
   erro genérica, sem indicar se o e-mail existe (Acceptance Scenario 2; FR-007).
4. Sem estar autenticado, acessar diretamente `http://localhost:3000/dashboard` →
   esperar redirect para `/login` (Acceptance Scenario 3; FR-006).

### US2 — Acesso ao Dashboard autenticado (P2)

1. Fazer login com credenciais válidas → no dashboard, verificar saudação/confirmação
   de sessão ativa e os cards não-funcionais do roadmap (Clientes, Tatuagens, Galeria,
   Financeiro, Estoque, Aftercare) sem nenhuma ação real associada (Acceptance
   Scenario 1; FR-008).
2. Invalidar a sessão manualmente (`DELETE FROM sessions WHERE user_id = '<id>'`) e
   tentar navegar/recarregar `/dashboard` → esperar redirect para `/login`
   (Acceptance Scenario 2; FR-010).

### US3 — Logout (P3)

1. Autenticado, acionar "Sair" → esperar invalidação da sessão e redirect para
   `/login` (Acceptance Scenario 1; FR-005).
2. Usar o botão "voltar" do navegador para tentar retornar ao `/dashboard` → esperar
   acesso negado e redirect para `/login` (Acceptance Scenario 2).

### Edge cases

- Acessar `/login` já autenticado → esperar redirect automático para `/dashboard`.
- Errar a senha 5 vezes seguidas para a mesma conta → 6ª tentativa (mesmo com senha
  correta) deve ser recusada com `429`; aguardar 10 minutos (ou ajustar
  `LOGIN_LOCKOUT_MINUTES` para teste) e confirmar que uma nova tentativa é aceita
  (FR-011; SC-006).
- Disparar duas requisições de login inválido simultâneas para a mesma conta (ex.:
  `xargs -P2` ou duas abas) → confirmar que `failed_login_attempts` reflete exatamente
  o número de tentativas processadas (sem subcontagem por condição de corrida — ver
  `plan.md` § Rate limiting transacional).
- Deletar o usuário diretamente no banco com uma sessão ativa, ou marcar
  `is_active = false`, → próxima chamada a `GET /api/auth/me` deve retornar `401`
  (cobre edge case de usuário removido/desativado).
- Enviar `POST /api/auth/logout` com um header `Origin` diferente de
  `FRONTEND_ORIGIN` (ex.: `curl -H "Origin: http://evil.example" ...`) → esperar `403`
  (proteção CSRF; FR-006/Princípio I). Repetir com o `Origin` correto → esperar `204`.
- Aguardar mais de 2h sem nenhuma requisição autenticada (ou ajustar
  `SESSION_TTL_MINUTES` para um valor curto em teste) → `GET /api/auth/me` deve
  retornar `401` (expiração por inatividade — sliding expiration; FR-010).
- Fazer requisições autenticadas periódicas a cada poucos minutos por mais de 2h no
  total → sessão deve permanecer válida (a atividade renova `expires_at`), confirmando
  o comportamento deslizante e não uma duração fixa de 2h desde o login.

## Testes automatizados

```bash
# Backend
cd backend
pytest tests/unit tests/integration tests/contract -v

# Frontend
cd frontend
npm run test
```

Critério de conclusão (Princípio VI): todos os testes acima devem passar, incluindo os
testes específicos de autenticação (login, logout, proteção de rota, hashing de senha)
antes de considerar a feature 001 concluída.

## Verificações de segurança manuais

- Inspecionar as respostas de `POST /api/auth/login`, `GET /api/auth/me` e qualquer
  outra rota: confirmar que `password_hash`, o token de sessão em texto puro e
  `token_hash` nunca aparecem no corpo da resposta (SC-005).
- Confirmar que o cookie de sessão tem as flags `HttpOnly`, `Secure` (produção) e
  `SameSite=Lax`, e que o nome usa o prefixo `__Host-` em produção (inspecionar via
  DevTools → Application → Cookies).
- Consultar `SELECT token_hash FROM sessions;` após um login e confirmar que o valor
  gravado **não** é igual ao token presente no cookie do browser (deve ser o
  SHA-256 hexadecimal do token, não o token em si) — valida
  `plan.md` § Armazenamento do token de sessão.
- Forçar um erro no backend (ex.: banco indisponível) e confirmar que a resposta HTTP
  não expõe stack trace nem mensagem interna (SC-003).
- Confirmar, inspecionando as respostas `401`/`429`, que nenhuma delas revela se o
  e-mail existe, se a conta está bloqueada ou se a senha estava correta — apenas
  mensagens genéricas (FR-007, plan.md § Rate limiting transacional).
