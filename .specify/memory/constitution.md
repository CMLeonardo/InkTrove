<!--
Sync Impact Report
Version change: 1.0.1 → 1.1.0 (minor: new principle added)
Modified principles: n/a
Added principles:
  - VIII. Contratos de API Explícitos e Previsíveis
Modified sections:
  - Stack Tecnológica / Análise de Compatibilidade: containerização revisada de
    multi-container (um serviço por container) para container único contendo Next.js,
    FastAPI e PostgreSQL, conforme decisão explícita do usuário.
Added sections: none
Removed sections: none
Deferred placeholders: none remaining
Templates requiring follow-up: none checked in this run (dependent templates are read at
runtime per command; not modified by this command per scope guard).
-->

# InkTrove Constitution

## Core Principles

### I. Segurança e Privacidade por Design (NON-NEGOTIABLE)

- Senhas NUNCA devem ser armazenadas em texto puro; DEVE-SE utilizar um algoritmo moderno
  de hashing de senha (ex.: Argon2id ou bcrypt).
- O hash da senha NUNCA deve ser retornado ao frontend em nenhuma resposta de API.
- A autenticação DEVE utilizar sessão ou token seguro (ex.: JWT assinado, ou sessão
  server-side com cookie `HttpOnly` + `Secure`).
- Todas as rotas privadas DEVEM exigir autenticação. Não há cadastro público de usuários;
  o usuário é inserido manualmente no banco.
- Todos os inputs DEVEM ser validados no backend, independentemente de qualquer validação
  já feita no frontend.
- DEVE-SE utilizar queries parametrizadas ou ORM; SQL dinâmico concatenado a partir de
  input do usuário é proibido.
- Secrets NUNCA devem ser versionados no código; DEVEM ser fornecidos via variáveis de
  ambiente, e o arquivo `.env` DEVE constar no `.gitignore`.
- Stack traces e detalhes internos de erro NÃO DEVEM ser expostos ao cliente.
- Logs NÃO DEVEM registrar credenciais, senhas, tokens ou dados pessoais desnecessários.
- Upload de arquivos DEVE validar tipo, tamanho e conteúdo, e armazenar fora de caminhos
  executáveis pelo servidor.
- DEVE-SE aplicar o princípio do menor privilégio em toda a stack (banco, filesystem,
  processos, futuras integrações).
- Dados pessoais e de anamnese são sensíveis por natureza; a arquitetura DEVE considerar
  minimização de dados e preparar o sistema para futura adequação à LGPD.

Rationale: o sistema armazena dados de saúde/anamnese e dados pessoais de clientes de
tatuagem — vazamento ou exposição indevida tem consequências legais e éticas sérias.
Segurança e privacidade não são features opcionais, são pré-condição de qualquer feature.

### II. Especificação Antes da Implementação (SDD)

- Nenhuma funcionalidade DEVE ser implementada sem uma specification aprovada.
- Requirements DEVEM preceder a implementation.
- Mudanças de requisito DEVEM atualizar a specification correspondente antes ou junto da
  mudança de código.
- Decisões arquiteturais relevantes DEVEM ser documentadas.
- A implementação DEVE seguir as especificações aprovadas; qualquer divergência exige
  atualizar a spec primeiro, não silenciosamente divergir no código.

Rationale: garante rastreabilidade entre intenção e código, essencial num projeto solo que
evoluirá em fases distintas ao longo do tempo, possivelmente com longos intervalos entre
sessões de trabalho.

### III. Separação de Responsabilidades

- DEVE haver separação clara entre frontend, API, regras de negócio e persistência.
- O frontend NÃO DEVE acessar o banco de dados diretamente.
- Regras de negócio DEVEM permanecer no backend, nunca no frontend nem em queries ad-hoc.
- DEVE-SE seguir os princípios de baixo acoplamento e alta coesão entre módulos.
- O código DEVE ser organizado para permitir evolução incremental (novas fases do
  roadmap) sem reescrita estrutural.

Rationale: o projeto crescerá por fases (clientes, tatuagens, galeria, financeiro,
estoque, aftercare); uma arquitetura em camadas evita retrabalho estrutural a cada fase
nova.

### IV. Qualidade e Consistência de Código

- Python DEVE seguir PEP 8 e usar type hints.
- TypeScript DEVE rodar em modo strict; o uso de `any` DEVE ser evitado.
- Código DEVE ser legível, modular e livre de duplicação evitável.
- Exceções DEVEM ser tratadas adequadamente — nunca silenciadas sem justificativa
  documentada.
- Linting e formatação DEVEM ser automatizados (ex.: ruff/black no backend, eslint/prettier
  no frontend) e verificados antes de uma feature ser considerada concluída.

Rationale: em um projeto solo de longo prazo, consistência automatizada substitui a
revisão de pares que normalmente pegaria esses desvios.

### V. Integridade de Dados

- O banco de dados DEVE ser PostgreSQL.
- Migrations são obrigatórias para toda mudança de schema; alterações manuais de schema
  fora de migration são proibidas.
- Foreign keys, constraints e integridade referencial DEVEM ser aplicadas no nível do
  banco, não apenas validadas na aplicação.
- Índices DEVEM ser criados quando justificáveis pelo padrão de consulta.
- A modelagem DEVE ser normalizada; desnormalização só é aceitável quando explicitamente
  justificada na specification.

Rationale: dados de clientes, anamnese e histórico de tatuagens exigem consistência
forte; o banco é a última linha de defesa contra corrupção de dados.

### VI. Disciplina de Testes

- Regras de negócio DEVEM possuir testes unitários.
- APIs DEVEM possuir testes de integração.
- Autenticação DEVE possuir testes específicos (login, logout, proteção de rotas,
  hashing de senha).
- Testes DEVEM passar antes de uma feature ser considerada concluída.

Rationale: sem testes automatizados, um projeto solo acumula regressões silenciosas a
cada nova fase adicionada ao sistema.

### VII. Simplicidade Incremental

- Priorizar simplicidade, segurança, manutenibilidade e evolução incremental acima de
  qualquer outra preocupação de design.
- Overengineering DEVE ser evitado — não implementar abstrações, camadas ou
  infraestrutura para necessidades futuras hipotéticas.
- Cada fase do roadmap DEVE ser implementada apenas quando iniciada; funcionalidades de
  fases futuras (Fase 02 em diante) NÃO DEVEM ser antecipadas durante o MVP.

Rationale: princípio geral explícito do projeto — evitar complexidade desnecessária em um
MVP de usuário único, mantendo espaço para evolução sem pagar o custo dela antecipadamente.

### VIII. Contratos de API Explícitos e Previsíveis

- As APIs DEVEM utilizar contratos explícitos de entrada e saída.
- Os schemas Pydantic DEVEM definir os contratos da API (request e response), nunca
  contratos implícitos inferidos apenas pelo código do handler.
- Erros da API DEVEM utilizar respostas estruturadas e consistentes (formato único de
  erro reutilizado em toda a aplicação).
- Códigos HTTP DEVEM representar adequadamente o resultado da operação (ex.: 201 para
  criação, 404 para não encontrado, 422 para validação, 401/403 para autenticação e
  autorização).
- Endpoints NÃO DEVEM retornar entidades internas do banco diretamente (ex.: modelos
  ORM/SQLAlchemy); a resposta DEVE sempre passar por um schema de saída dedicado.

Rationale: com o frontend Next.js/TypeScript consumindo a API via HTTP como camada
desacoplada (Princípio III), contratos explícitos evitam acoplamento acidental entre o
modelo de banco e a superfície pública da API, tornam a integração previsível e permitem
que o frontend tipe as respostas com confiança.

## Stack Tecnológica

- Backend: Python + FastAPI.
- Banco de dados: PostgreSQL.
- Frontend: Next.js + React + TypeScript (modo strict, conforme Princípio IV).
- Containerização: Docker Desktop, com Next.js, FastAPI e PostgreSQL executando em um
  único container (sem separação em múltiplos containers/`docker-compose`).
- Ambiente: desenvolvimento local (MVP).
- Controle de versão: Git.

### Análise de Compatibilidade da Stack

- **FastAPI + Next.js**: combinação padrão de mercado para separação API/SSR. Como são
  processos/origens distintos, o backend DEVE configurar CORS explicitamente (allowlist de
  origem do frontend, sem `*` em produção) e Next.js DEVE consumir a API apenas via chamadas
  HTTP — nunca acesso direto ao banco, reforçando o Princípio III.
- **Autenticação entre camadas**: com frontend e backend desacoplados, a sessão/token
  seguro do Princípio I DEVE ser transportado via cookie `HttpOnly` + `Secure` (preferível,
  evita exposição do token a JavaScript no Next.js) ou via header `Authorization` com token
  de curta duração; a escolha DEVE ser registrada na specification do MVP.
- **FastAPI + PostgreSQL**: compatibilidade nativa via driver assíncrono (ex.:
  `asyncpg`/SQLAlchemy 2.x async ou psycopg3) e Alembic para migrations, atendendo ao
  Princípio V (migrations obrigatórias).
- **Docker Desktop (container único)**: compatível com todos os componentes acima, desde
  que os processos (Next.js, FastAPI, PostgreSQL) sejam gerenciados dentro do container por
  um supervisor de processos (ex.: `supervisord`), já que a imagem base do Docker roda
  apenas um processo principal por padrão. Variáveis de ambiente DEVEM ser injetadas via
  `.env` não versionado (Princípio I), nunca hardcoded no `Dockerfile`. Os dados do
  PostgreSQL DEVEM ser persistidos via volume Docker montado no host, para sobreviver a
  rebuilds do container (Princípio V — integridade de dados).
- Trade-off aceito conscientemente: container único simplifica o setup local do MVP
  (Princípio VII), em troca de perder o isolamento e a escalabilidade independente por
  serviço que um `docker-compose` multi-container ofereceria. Essa decisão DEVE ser
  revisitada se o projeto migrar para um ambiente de produção multiusuário.
- **TypeScript strict (Next.js) + type hints (FastAPI)**: ambos os lados tipam fronteiras de
  dados; contratos de API (ex.: schemas Pydantic) DEVEM ser a fonte da verdade para os
  tipos usados no frontend, evitando divergência de shape entre backend e cliente.
- Nenhuma incompatibilidade identificada entre os componentes da stack. Riscos residem em
  configuração (CORS, cookies, variáveis de ambiente por container), não na escolha das
  tecnologias.

## Escopo do MVP e Roadmap

O MVP é local, single-user, e cobre exclusivamente: login, autenticação, dashboard,
logout e proteção de rotas, com o usuário inserido manualmente no PostgreSQL (sem
cadastro público).

Fora do escopo do MVP (fases futuras; cada uma exige sua própria specification antes de
qualquer implementação, conforme Princípio II):

- Fase 02 — Clientes: cadastro manual, busca, ficha, anamnese, consentimento.
- Fase 03 — Tatuagens: criação de trabalho, fotos, estilo, local do corpo, agulhas,
  tintas, máquina, sessões, histórico.
- Fase 04 — Galeria inteligente: busca, filtros, tags, histórico, visualização de fotos.
- Fase 05 — Financeiro: sessões, valor/hora, pagamentos, relatórios.
- Fase 06 — Estoque: produtos, quantidade, entrada, saída, baixa automática.
- Fase 07 — Aftercare: templates, e-mail/WhatsApp, lembrete de 30 dias, foto cicatrizada.

Nenhuma fase futura DEVE ser iniciada sem specification própria.

## Workflow de Git

- Commits DEVEM ser pequenos e relacionados a uma única mudança lógica.
- Secrets NUNCA DEVEM ser versionados.
- `.gitignore` DEVE ser utilizado e manter `.env` e artefatos sensíveis fora do controle
  de versão.
- Branches de feature DEVEM ser usadas quando apropriado para isolar trabalho em
  andamento.

## Governance

Esta constituição tem precedência sobre qualquer outra prática, convenção ou preferência
de implementação dentro do projeto InkTrove.

- Emendas a esta constituição DEVEM ser documentadas, incluindo o motivo da mudança e o
  impacto sobre specs e plans existentes.
- Versionamento segue semantic versioning: MAJOR para remoção ou redefinição incompatível
  de princípios; MINOR para adição de princípio ou seção; PATCH para clarificações e
  correções de texto.
- Toda specification, plano e revisão de código DEVE verificar conformidade com os
  princípios aqui definidos.
- Complexidade que viole o Princípio VII (Simplicidade Incremental) DEVE ser
  explicitamente justificada na specification correspondente.
- Divergências entre esta constituição e specs/plans existentes DEVEM ser resolvidas
  atualizando a constituição (se for uma decisão consciente) ou a spec (se for um desvio
  não intencional).

**Version**: 1.1.0 | **Ratified**: 2026-09-18 | **Last Amended**: 2026-09-18
