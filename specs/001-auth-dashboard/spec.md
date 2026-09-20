# Feature Specification: MVP - Login, Autenticação e Dashboard

**Feature Branch**: `001-auth-dashboard`

**Created**: 2026-09-19

**Status**: Draft

**Input**: User description: "MVP do InkTrove: login, autenticação (sessão/token seguro), dashboard, logout e proteção de rotas, para um único usuário (tatuador) inserido manualmente no banco PostgreSQL. Sem cadastro público. Escopo definido pela constitution do projeto."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Login com e-mail e senha (Priority: P1)

Como tatuador (único usuário do sistema), quero entrar com meu e-mail e senha para acessar
minha área privada de trabalho.

**Why this priority**: Sem login funcional, nenhuma outra parte do sistema é acessível.
É o requisito mínimo para o MVP ter qualquer valor.

**Independent Test**: Pode ser testado isoladamente inserindo um usuário no banco,
acessando a tela de login, informando credenciais válidas e verificando que o acesso é
concedido; e informando credenciais inválidas e verificando que o acesso é negado.

**Acceptance Scenarios**:

1. **Given** um usuário válido cadastrado no banco, **When** ele informa e-mail e senha
   corretos na tela de login, **Then** o sistema concede acesso e redireciona para o
   dashboard.
2. **Given** um usuário válido cadastrado no banco, **When** ele informa e-mail ou senha
   incorretos, **Then** o sistema nega o acesso e exibe uma mensagem de erro genérica, sem
   indicar se o e-mail existe ou não.
3. **Given** nenhum usuário autenticado, **When** alguém tenta acessar diretamente a URL do
   dashboard, **Then** o sistema redireciona para a tela de login.

---

### User Story 2 - Acesso ao Dashboard autenticado (Priority: P2)

Como tatuador autenticado, quero ver uma área inicial (dashboard) que confirme que estou
logado, para saber que meu acesso está ativo e seguro.

**Why this priority**: É a "casa" pós-login; sem ela o login não leva a lugar nenhum
observável, mas o valor central do MVP já está entregue pelo login/proteção de rotas.

**Independent Test**: Pode ser testado fazendo login e verificando que o dashboard é
exibido com as informações mínimas de conta, sem depender de nenhuma outra fase do
roadmap (clientes, tatuagens, etc.).

**Acceptance Scenarios**:

1. **Given** um usuário autenticado, **When** ele acessa o dashboard, **Then** o sistema
   exibe uma saudação/confirmação da sessão ativa e cards não-funcionais representando as
   fases futuras do roadmap (Clientes, Tatuagens, Galeria, Financeiro, Estoque,
   Aftercare), sem funcionalidade real nesses cards neste MVP.
2. **Given** um usuário autenticado no dashboard, **When** a sessão expira ou é invalidada,
   **Then** uma nova tentativa de interagir com rotas privadas redireciona para o login.

---

### User Story 3 - Logout (Priority: P3)

Como tatuador autenticado, quero poder sair da minha conta explicitamente, para encerrar
minha sessão com segurança, especialmente em computadores compartilhados do estúdio.

**Why this priority**: Complementa o ciclo de autenticação; sem logout explícito, a sessão
só termina por expiração natural, o que é um risco de segurança menor mas ainda relevante.

**Independent Test**: Pode ser testado fazendo login, acionando "logout" e verificando que
o acesso a rotas privadas passa a ser negado até um novo login.

**Acceptance Scenarios**:

1. **Given** um usuário autenticado, **When** ele aciona a opção de logout, **Then** a
   sessão é invalidada e o sistema redireciona para a tela de login.
2. **Given** uma sessão já encerrada por logout, **When** o usuário tenta acessar o
   dashboard novamente (ex.: via botão "voltar" do navegador), **Then** o sistema nega o
   acesso e redireciona para o login.

---

### Edge Cases

- O que acontece quando o usuário tenta acessar `/login` já estando autenticado? O sistema
  DEVE redirecioná-lo diretamente para o dashboard, sem pedir credenciais novamente.
- O que acontece quando a sessão expira enquanto o usuário está com o dashboard aberto e
  ele tenta interagir com a página? A próxima requisição autenticada DEVE falhar com
  redirecionamento para login, sem expor erro técnico.
- Como o sistema trata múltiplas tentativas de login malsucedidas seguidas? O sistema
  DEVE aplicar um bloqueio temporário do login após um número definido de tentativas
  falhas consecutivas (rate limiting), liberando novas tentativas automaticamente após o
  período de bloqueio expirar.
- O que acontece se o único usuário do sistema for removido/desativado diretamente no
  banco enquanto tem uma sessão ativa? O sistema DEVE invalidar o acesso na próxima
  verificação de sessão.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: O sistema DEVE permitir que o usuário faça login informando e-mail e senha.
- **FR-002**: O sistema DEVE validar as credenciais contra o único usuário previamente
  cadastrado (de forma manual) no banco de dados — não há cadastro público de novos
  usuários.
- **FR-003**: O sistema NUNCA DEVE armazenar a senha em texto puro; DEVE utilizar hashing
  moderno de senha para verificação de credenciais.
- **FR-004**: O sistema DEVE manter uma sessão autenticada segura entre requisições após
  login bem-sucedido, sem nunca expor o hash da senha em nenhuma resposta.
- **FR-005**: O sistema DEVE permitir logout explícito, invalidando a sessão ativa
  imediatamente.
- **FR-006**: O sistema DEVE proteger todas as rotas privadas (incluindo o dashboard),
  exigindo autenticação válida; requisições sem sessão válida DEVEM ser redirecionadas
  para o login (interfaces web) ou recusadas com código HTTP apropriado (chamadas de API).
- **FR-007**: O sistema DEVE exibir uma mensagem de erro genérica em caso de credenciais
  inválidas, sem revelar se o e-mail informado existe na base.
- **FR-008**: O sistema DEVE exibir um dashboard após login bem-sucedido, confirmando a
  sessão ativa e apresentando cards não-funcionais representando as fases futuras do
  roadmap (Clientes, Tatuagens, Galeria, Financeiro, Estoque, Aftercare) como preview,
  sem nenhuma funcionalidade real associada a esses cards neste MVP.
- **FR-009**: O sistema DEVE responder a tentativas de acesso não autenticado a recursos
  de API com código HTTP 401, e a erros de validação com código HTTP apropriado (ex.: 422),
  sem expor stack traces ou detalhes internos.
- **FR-010**: O sistema DEVE expirar a sessão automaticamente após  2 horas sem requisições autenticadas do usuário, exigindo novo
  login para continuar.
- **FR-011**: O sistema DEVE bloquear temporariamente novas tentativas de login após 5 tentativas falhas consecutivas para a mesma conta (rate limiting),
  liberando automaticamente o login após 10 minutos de bloqueio expirar.

### Key Entities

- **Usuário (Tatuador)**: representa o único usuário autorizado do sistema. Atributos
  relevantes: e-mail (identificador de login), senha (armazenada apenas como hash). Não há
  relacionamento com outras entidades neste MVP — perfis de cliente e dados de tatuagem
  pertencem a fases futuras do roadmap.
- **Sessão**: representa o estado de autenticação ativo de um usuário logado. Atributos
  relevantes: identificador de sessão/token, momento de criação, momento de expiração.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Um usuário com credenciais válidas consegue fazer login e chegar ao
  dashboard em menos de 10 segundos, em condições normais de rede.
- **SC-002**: 100% das tentativas de acesso a rotas privadas sem sessão válida são
  bloqueadas e redirecionadas para o login (nenhum acesso indevido é possível).
- **SC-003**: 100% das respostas de erro de autenticação e autorização não expõem stack
  traces, mensagens internas do sistema ou detalhes que revelem a existência de uma conta.
- **SC-004**: Após acionar logout, 100% das tentativas subsequentes de acessar rotas
  privadas com a sessão antiga são negadas.
- **SC-005**: Nenhuma resposta do sistema, em nenhum cenário, retorna a senha em texto
  puro ou o hash da senha do usuário.
- **SC-006**: Após o número definido de tentativas de login falhas consecutivas, 100% das
  tentativas subsequentes dentro da janela de bloqueio são recusadas, mesmo com
  credenciais corretas.
- **SC-007**: Uma sessão sem atividade por mais tempo que o limite definido deixa de dar
  acesso a rotas privadas, exigindo novo login.

## Assumptions

- Existe exatamente um usuário autorizado no MVP, inserido manualmente no banco antes do
  primeiro uso; não há fluxo de auto-cadastro nem recuperação de senha automatizada nesta
  fase (recuperação de senha, se necessária, é feita manualmente no banco pelo próprio
  tatuador/administrador).
- O mecanismo de sessão seguirá a decisão já registrada na constitution do projeto: sessão
  ou token seguro, com hashing moderno de senha e nenhuma exposição de hash ao frontend.
- O dashboard, neste MVP, não exibe dados de clientes, tatuagens, financeiro ou estoque —
  essas informações pertencem a fases futuras do roadmap e estão fora de escopo aqui.
- Não há suporte a múltiplos usuários, papéis/permissões ou recuperação de senha
  self-service nesta fase; isso pode ser reavaliado em fases futuras caso o sistema deixe
  de ser single-user.
- O ambiente de execução é o desenvolvimento local definido na constitution; não há
  requisitos de disponibilidade multi-região ou alta escala neste MVP.
