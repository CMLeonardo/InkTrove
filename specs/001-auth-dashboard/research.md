# Phase 0 Research: MVP - Login, Autenticação e Dashboard

## 1. Mecanismo de sessão: server-side session vs. JWT

**Decision**: Sessão server-side com token opaco, transportado via cookie `HttpOnly` +
`Secure` + `SameSite=Lax`, validado a cada requisição contra a tabela `sessions` no
PostgreSQL.

**Rationale**:
- A constitution (Princípio I e seção de Análise de Compatibilidade da Stack) permite
  explicitamente as duas opções e delega a escolha final à specification/plano do MVP.
- Logout explícito (US3/FR-005) exige invalidação imediata. Com JWT stateless, isso
  exigiria uma blocklist adicional (ex.: Redis ou tabela de tokens revogados) — mais
  infraestrutura do que uma tabela `sessions` simples, violando o Princípio VII
  (Simplicidade Incremental) sem necessidade real no MVP single-user.
- Expiração por inatividade de 2h (FR-010) é natural com sessão server-side (basta
  comparar/atualizar `expires_at` a cada requisição autenticada); com JWT seria preciso
  reemitir tokens periodicamente para simular sessão deslizante, adicionando
  complexidade.
- Single-user e único container tornam o custo de uma consulta extra ao Postgres por
  requisição desprezível — não há motivo de escala para preferir um mecanismo stateless.

**Alternatives considered**:
- **JWT assinado (stateless)**: rejeitado para este MVP por exigir mecanismo adicional
  de revogação para atender logout imediato (FR-005) e expiração por inatividade
  (FR-010) sem reintroduzir estado no servidor de qualquer forma — o que anularia a
  vantagem de ser stateless.
- **JWT + tabela de revogação**: tecnicamente equivalente em complexidade a uma tabela
  de sessões, porém mais artefatos (geração/verificação de assinatura, gestão de chave)
  sem benefício adicional no single-user MVP. Rejeitado por Princípio VII.

## 2. Algoritmo de hashing de senha

**Decision**: Argon2id via biblioteca `argon2-cffi`.

**Rationale**: Citado explicitamente como exemplo preferencial na constitution
(Princípio I), é o algoritmo recomendado atualmente (OWASP) para hashing de senha,
resistente a ataques de GPU/ASIC via custo de memória configurável.

**Alternatives considered**:
- **bcrypt**: também citado na constitution como aceitável; rejeitado apenas por
  preferência (Argon2id é o padrão mais moderno recomendado pela OWASP), não há
  incompatibilidade técnica.

## 3. Rate limiting de tentativas de login (FR-011)

**Decision**: Contadores simples em colunas da própria tabela `users`
(`failed_login_attempts`, `locked_until`), sem infraestrutura externa (sem Redis).

**Rationale**: Single-user MVP — não há necessidade de rate limiting distribuído entre
múltiplas instâncias. Uma coluna incrementada a cada falha e resetada a cada sucesso,
com `locked_until` calculado como `now() + 10min` ao atingir 5 falhas consecutivas,
resolve o requisito com o menor número de componentes (Princípio VII), mantendo a
integridade via constraint/default no banco (Princípio V).

**Alternatives considered**:
- **Redis com TTL**: mais adequado para múltiplas instâncias/alta concorrência;
  rejeitado por overengineering em um MVP de container único e usuário único.
- **Tabela dedicada `login_attempts` (log de tentativas)**: permitiria auditoria mais
  rica, mas não é exigido por nenhum FR/SC do MVP; adiado para fase futura se
  necessário.

## 4. Proteção de rotas no Next.js

**Decision**: Duas camadas — (1) `middleware.ts` do Next.js verifica a *presença* do
cookie de sessão e redireciona para `/login` imediatamente se ausente (checagem leve,
sem round-trip ao backend); (2) cada página privada (Server Component) chama
`GET /api/auth/me` no backend a cada carregamento; uma resposta `401` redireciona para
`/login`. Isso cobre o edge case de sessão expirada/invalidada mesmo com cookie ainda
presente (ex.: botão "voltar" do navegador, expiração por inatividade).

**Rationale**: O middleware sozinho não pode validar a sessão contra o Postgres sem
custo de round-trip em toda requisição estática; a checagem de presença de cookie é
suficiente para bloquear acesso direto sem sessão nenhuma (Edge Case 1), enquanto a
validação real acontece no Server Component, que já precisa buscar dados do usuário
para o dashboard mesmo assim. **A presença do cookie nunca deve ser tratada como prova
de autenticação** — um cookie presente porém expirado, revogado, ou de um usuário
desativado ainda deve resultar em `401` do FastAPI e redirecionamento para `/login`;
o middleware apenas decide *quando vale a pena* tentar a rota privada, nunca *se o
acesso é permitido*.

**Alternatives considered**:
- **Validar sessão inteira dentro do middleware (Edge Runtime)**: exigiria acesso ao
  Postgres a partir do Edge Runtime do Next.js, o que a constitution proíbe
  explicitamente (frontend não deve acessar o banco diretamente, e a comunicação deve
  ser via HTTP com o backend) — rejeitado por violar o Princípio III.

## 5. Dependências e versões

**Decision**: Python 3.12 + FastAPI + SQLAlchemy 2.x (async, `asyncpg`) + Alembic +
Pydantic v2 + `argon2-cffi`; Next.js 14+ (App Router) + React 18 + TypeScript 5.x strict.

**Rationale**: Stack fixada pela constitution (`Backend: Python + FastAPI`,
`Banco de dados: PostgreSQL`, `Frontend: Next.js + React + TypeScript`). Versões
escolhidas são as atuais estáveis com suporte async nativo compatível entre si
(SQLAlchemy 2.x async + `asyncpg` é a combinação recomendada citada na análise de
compatibilidade da própria constitution).

**Alternatives considered**: Nenhuma — a stack é normativa (NON-NEGOTIABLE via
constitution), pesquisa restrita à escolha de versões/bibliotecas auxiliares.

## 6. Armazenamento do token de sessão: texto puro vs. hash

**Decision**: O token de sessão em si nunca é persistido — apenas `SHA-256(token)` é
armazenado em `sessions.token_hash` (coluna `UNIQUE`, indexada). O token original,
gerado com `secrets.token_urlsafe(32)`, existe apenas no cookie do browser e em memória
durante a requisição.

**Rationale**: Um dump ou vazamento do banco PostgreSQL não deve, por si só, permitir a
um atacante se passar por uma sessão ativa. Como o hash não é reversível, o valor
armazenado não pode ser reapresentado como cookie válido — mesma lógica de defesa já
aplicada a `users.password_hash` (Princípio I). SHA-256 é suficiente aqui (diferente do
hashing de senha) porque o token já possui alta entropia (256 bits, gerado
criptograficamente) — não há necessidade de um algoritmo lento/custoso como Argon2id
para proteger contra força bruta, já que o espaço de busca é inviável na prática.

**Alternatives considered**:
- **Armazenar o token em texto puro**: rejeitado — um vazamento do banco exporia
  diretamente credenciais de sessão utilizáveis, sem esforço adicional do atacante.
- **HMAC-SHA256 com chave de aplicação**: adicionaria defesa extra caso o algoritmo de
  hash em si fosse alvo de ataque, mas para um valor já aleatório de 256 bits isso é
  complexidade desnecessária no MVP (Princípio VII); pode ser revisitado se o modelo de
  ameaça mudar.

## 7. Proteção CSRF

**Decision**: `SameSite=Lax` no cookie de sessão + validação de header `Origin`
(com fallback para `Referer`) contra `FRONTEND_ORIGIN`, aplicada apenas às rotas
mutáveis desta feature (`POST /api/auth/login`, `POST /api/auth/logout`). Ausência ou
divergência de `Origin`/`Referer` resulta em `403` (fail-closed).

**Rationale**: Sessão baseada em cookie é inerentemente vulnerável a CSRF caso nenhuma
defesa adicional exista, pois o browser anexa o cookie automaticamente em requisições
cross-site. `SameSite=Lax` já neutraliza a maioria dos vetores práticos (o cookie não é
enviado em requisições `POST` cross-site iniciadas por terceiros); a validação de
`Origin`/`Referer` é uma segunda camada de defesa em profundidade, usando apenas
headers HTTP já presentes na requisição — sem exigir estado adicional no servidor nem
no cliente (Princípio VII).

**Alternatives considered**:
- **Double-submit cookie token / synchronizer token pattern**: mais robusto para
  aplicações multi-origem complexas, mas exige gerar, transportar e validar um token
  adicional (armazenamento ou assinatura extra) — overengineering para um MVP
  single-user com uma única origem de frontend conhecida. Rejeitado por Princípio VII.
- **Confiar apenas em `SameSite=Lax` sem checagem de `Origin`/`Referer`**: rejeitado
  porque `SameSite=Lax` ainda permite navegação top-level `GET` cross-site com cookie
  anexado (não é uma garantia absoluta para todos os navegadores/cenários legados);
  validar `Origin`/`Referer` nas rotas mutáveis é uma defesa barata e explícita.

## 8. Atributos do cookie de sessão e prefixo `__Host-`

**Decision**: Em produção, o cookie de sessão usa o nome `__Host-inktrove_session` com
`HttpOnly`, `Secure`, `SameSite=Lax`, `Path=/` e sem `Domain`. Em desenvolvimento local
(HTTP, sem TLS), o nome cai para `inktrove_session` (sem prefixo) com `Secure=false`,
pois o prefixo `__Host-` exige `Secure=true` por especificação do navegador. Toda a
configuração é centralizada em variáveis de ambiente
(`SESSION_COOKIE_NAME`, `SESSION_COOKIE_SECURE`, `SESSION_COOKIE_SAMESITE`), nunca
hardcoded.

**Rationale**: O prefixo `__Host-` é uma proteção adicional do próprio navegador contra
sobrescrita do cookie por sub-domínios ou por respostas de outros paths — reduz a
superfície de ataques de "cookie injection" sem custo de implementação. Como o MVP roda
localmente sobre HTTP puro (sem certificado TLS), forçar `Secure=true`
incondicionalmente tornaria o cookie inutilizável em desenvolvimento; por isso o nome e
os atributos são configuráveis por ambiente em vez de fixos no código.

**Alternatives considered**:
- **Usar sempre `__Host-` e exigir HTTPS local (mkcert/certificado self-signed) desde
  já**: mais consistente entre ambientes, mas adiciona um passo de setup obrigatório ao
  MVP sem necessidade imediata; documentado como melhoria futura, não como requisito.
- **Nunca usar o prefixo `__Host-`, mesmo em produção**: mais simples, mas abre mão de
  uma proteção de baixo custo já suportada nativamente pelos navegadores modernos.

## 9. Rate limiting concorrente-seguro

**Decision**: A leitura e atualização de `users.failed_login_attempts` /
`users.locked_until` ocorrem dentro de uma transação que adquire lock de linha via
`SELECT ... FOR UPDATE` no início do processamento de cada tentativa de login para
aquele `user_id`, antes de decidir o novo estado do contador/bloqueio.

**Rationale**: Sem lock explícito, duas requisições de login concorrentes para a mesma
conta poderiam ler o mesmo valor de `failed_login_attempts` e gravar o mesmo
incremento, subcontando tentativas reais (condição de corrida clássica read-modify-write).
`SELECT ... FOR UPDATE` é suportado nativamente pelo PostgreSQL/SQLAlchemy, não exige
nenhuma infraestrutura adicional, e o custo de serializar tentativas concorrentes *para
a mesma conta* é irrelevante em um sistema single-user (não há contenção real entre
contas diferentes, já que cada uma tem sua própria linha/lock).

**Alternatives considered**:
- **Redis com `INCR` atômico**: resolveria a atomicidade de forma distribuída, mas
  introduz um componente de infraestrutura extra sem necessidade em um MVP single-user
  de container único. Rejeitado por Princípio VII.
- **Optimistic locking (coluna de versão + retry)**: funcionalmente equivalente, porém
  mais complexo de implementar corretamente (loop de retry) do que um `SELECT ... FOR
  UPDATE` direto para este caso de uso de baixíssima concorrência.

## Status

Todos os itens `NEEDS CLARIFICATION` do Technical Context foram resolvidos. Nenhuma
pergunta pendente para o usuário — as decisões acima seguem diretamente das restrições
já explícitas na constitution e na specification, refinadas nesta revisão de segurança
(itens 6–9) sem introduzir conflitos com decisões anteriores (itens 1–5).
