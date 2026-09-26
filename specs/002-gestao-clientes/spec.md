# Feature Specification: Fase 02 - Gestão de Clientes

**Feature Branch**: `002-gestao-clientes`

**Created**: 2026-09-22

**Status**: Draft (revisado após rodada de esclarecimentos em 2026-09-22)

**Input**: User description: "Fase 02 do InkTrove: Gestão de Clientes — módulo de base cadastral (dados pessoais, contato, anamnese, consentimento e observações) para usuários autenticados, servindo de fundação para o futuro módulo de Tatuagens."

## Visão Geral

O InkTrove é uma aplicação privada de gestão para uma tatuadora. A Fase 01 já entregou
autenticação, sessão, logout e um dashboard com proteção de rotas para o único usuário do
sistema. Esta feature (Fase 02, conforme roadmap da constitution) cria o módulo de
**Clientes**: a base cadastral central que será referenciada por praticamente todas as
fases futuras do roadmap (Tatuagens, Financeiro, Galeria, Aftercare).

O usuário autenticado poderá cadastrar, listar, pesquisar, visualizar, editar, desativar
e reativar clientes, além de registrar dados de anamnese, consentimento e observações
gerais associados a cada cliente. Nenhum dado de cliente é acessível sem autenticação
válida, e nenhum dado é apagado ao desativar um cliente — o histórico deve permanecer
disponível para uso em fases futuras (principalmente o módulo de Tatuagens).

Esta feature **não** implementa tatuagens, fotos, financeiro, estoque, agendamento,
lembretes automáticos, integração com WhatsApp/e-mail, múltiplos usuários ou sistema de
permissões — apenas garante que a modelagem de Cliente não impeça esses relacionamentos
futuros.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Cadastro de novo cliente (Priority: P1)

Como tatuadora autenticada, quero cadastrar um novo cliente informando ao menos seu nome
completo, para começar a construir a base cadastral que sustentará os atendimentos
futuros.

**Why this priority**: Sem a capacidade de cadastrar clientes, nenhuma outra
funcionalidade deste módulo (listar, pesquisar, editar, anamnese, consentimento) tem
dados para operar. É o requisito mínimo que já entrega valor real (começar a base
cadastral) mesmo isoladamente.

**Independent Test**: Pode ser testado isoladamente fazendo login, acessando a área de
Clientes, preenchendo o formulário de cadastro apenas com o nome completo e verificando
que o cliente passa a existir no sistema com status ativo e data de cadastro registrada.

**Acceptance Scenarios**:

1. **Given** um usuário autenticado na área de Clientes, **When** ele informa apenas o
   nome completo de um novo cliente e confirma o cadastro, **Then** o sistema cria o
   cliente com status "ativo", registra a data/hora de cadastro e exibe confirmação,
   mesmo sem nenhum dado de contato preenchido.
2. **Given** um usuário autenticado preenchendo o cadastro, **When** ele deixa o nome
   completo em branco, ou informa um dado em formato inválido em qualquer campo
   preenchido (ex.: e-mail malformado, data de nascimento inválida), **Then** o sistema
   recusa o cadastro e exibe os erros de validação de forma estruturada, sem salvar
   dados parciais.
3. **Given** um usuário não autenticado, **When** ele tenta acessar o cadastro de
   clientes (diretamente pela API ou pela URL), **Then** o sistema nega o acesso.
4. **Given** um usuário autenticado preenchendo o cadastro de um novo cliente, **When**
   o nome completo, telefone, WhatsApp ou e-mail informado coincide com o de um cliente
   já existente, **Then** o sistema alerta o usuário sobre a possível duplicidade antes
   de concluir o cadastro, sem bloquear a operação.
5. **Given** o alerta de possível duplicidade exibido, **When** o usuário confirma que
   deseja prosseguir mesmo assim, **Then** o sistema cria o novo cliente normalmente,
   como um registro independente do(s) cliente(s) semelhante(s) encontrado(s).

---

### User Story 2 - Listagem e pesquisa de clientes ativos (Priority: P2)

Como tatuadora autenticada, quero visualizar a lista de clientes cadastrados e pesquisar
por nome, telefone ou e-mail, para localizar rapidamente um cliente no dia a dia do
estúdio, mesmo lembrando apenas parte da informação.

**Why this priority**: Depois de existir ao menos um cliente cadastrado (US1), a
capacidade de encontrá-lo é o que torna a base cadastral útil no uso diário.

**Independent Test**: Pode ser testado cadastrando alguns clientes, acessando a
listagem e verificando que nome, telefone/WhatsApp, e-mail, data de cadastro e status
são exibidos corretamente; e pesquisando por um trecho, em qualquer caixa, de um nome,
telefone ou e-mail de um cliente específico e verificando que ele aparece no resultado.

**Acceptance Scenarios**:

1. **Given** clientes cadastrados no sistema, **When** o usuário autenticado acessa a
   listagem de clientes, **Then** o sistema exibe, para cada cliente ativo, nome,
   telefone/WhatsApp, e-mail, data de cadastro e status.
2. **Given** a listagem padrão de clientes, **When** existir ao menos um cliente
   desativado, **Then** esse cliente NÃO aparece na listagem padrão.
3. **Given** a tela de listagem, **When** o usuário pesquisa por um trecho parcial,
   em qualquer combinação de maiúsculas/minúsculas, do nome, telefone ou e-mail de um
   cliente ativo, **Then** o sistema retorna esse cliente entre os resultados.
4. **Given** a tela de listagem, **When** o usuário pesquisa por um termo que não
   corresponde a nenhum cliente ativo, **Then** o sistema exibe uma lista vazia sem
   erro.
5. **Given** a tela de listagem, **When** o campo de pesquisa está vazio, **Then** o
   sistema exibe a listagem padrão completa de clientes ativos.

---

### User Story 3 - Visualização da ficha completa do cliente (Priority: P2)

Como tatuadora autenticada, quero abrir a ficha completa de um cliente para ver, em um
só lugar, seus dados pessoais, contato, anamnese, consentimento e observações antes de
um atendimento.

**Why this priority**: É o momento em que a informação cadastrada (US1) e futuramente
registrada (anamnese/consentimento, US4) é efetivamente consultada para apoiar o
atendimento — tão essencial quanto a listagem para o uso real do sistema.

**Independent Test**: Pode ser testado cadastrando um cliente com dados de anamnese e
consentimento preenchidos, abrindo sua ficha a partir da listagem e verificando que
todos os campos são exibidos corretamente e sem omissões.

**Acceptance Scenarios**:

1. **Given** um cliente ativo cadastrado, **When** o usuário abre sua ficha completa,
   **Then** o sistema exibe dados pessoais, contato, anamnese, consentimento e
   observações gerais, mesmo que alguns campos ainda não tenham sido preenchidos.
2. **Given** um cliente desativado, **When** o usuário acessa diretamente a ficha desse
   cliente (ex.: a partir de um histórico futuro), **Then** o sistema exibe a ficha
   normalmente, indicando visivelmente que o cliente está inativo.
3. **Given** um identificador de cliente inexistente, **When** o usuário tenta abrir a
   ficha, **Then** o sistema informa que o cliente não foi encontrado, sem expor
   detalhes internos.

---

### User Story 4 - Registro de anamnese, consentimento e observações (Priority: P3)

Como tatuadora autenticada, quero registrar e atualizar as informações de anamnese
(alergias, pele, cicatrização, medicamentos, outras observações relevantes), o
consentimento do cliente e observações gerais, para manter o histórico clínico e legal
do cliente atualizado — como informações relatadas pelo cliente ou por mim, sem que o
sistema tente interpretá-las.

**Why this priority**: É informação sensível e importante para a segurança do
atendimento, mas depende logicamente de o cliente já existir (US1) e normalmente é
preenchida/atualizada ao longo do relacionamento com o cliente, não obrigatoriamente no
momento do cadastro.

**Independent Test**: Pode ser testado abrindo a ficha de um cliente existente,
preenchendo ou atualizando os campos de anamnese, consentimento e observações, salvando
e verificando que os dados persistem corretamente na ficha.

**Acceptance Scenarios**:

1. **Given** um cliente ativo sem anamnese preenchida, **When** o usuário preenche
   qualquer subconjunto dos campos de anamnese e salva, **Then** o sistema associa
   essas informações ao cliente, exibe-as na ficha exatamente como informadas, e não
   realiza nenhuma interpretação, diagnóstico ou classificação sobre elas.
2. **Given** um cliente ativo, **When** o usuário registra o consentimento (status,
   data/hora, versão do termo quando aplicável, observação) e salva, **Then** o sistema
   associa esse registro — representando o estado atual do consentimento — ao cliente.
3. **Given** um cliente com anamnese/consentimento já preenchidos, **When** o usuário
   edita esses dados, **Then** o sistema substitui os valores anteriores pelos novos
   (não mantém histórico de versões anteriores nesta fase) e preserva a associação com
   o cliente correto.
4. **Given** um usuário preenchendo anamnese/consentimento, **When** ele informa um dado
   em formato inválido (ex.: data/hora de consentimento inválida, status de
   consentimento fora dos valores aceitos), **Then** o sistema recusa a atualização e
   exibe o erro de forma estruturada.

---

### User Story 5 - Edição dos dados cadastrais do cliente (Priority: P4)

Como tatuadora autenticada, quero editar os dados pessoais e de contato de um cliente já
cadastrado, para manter as informações corretas quando algo muda (ex.: telefone novo,
endereço novo).

**Why this priority**: Importante para manter a qualidade dos dados ao longo do tempo,
mas depende de já existir um cliente cadastrado e é usado com menor frequência que
cadastro, listagem/busca e consulta da ficha.

**Independent Test**: Pode ser testado abrindo a ficha de um cliente existente,
alterando um ou mais dados pessoais/de contato, salvando e verificando que a ficha
reflete os novos valores.

**Acceptance Scenarios**:

1. **Given** um cliente ativo cadastrado, **When** o usuário altera um ou mais de seus
   dados pessoais ou de contato e salva, **Then** o sistema atualiza o registro e passa
   a exibir os novos valores na ficha e na listagem.
2. **Given** um usuário editando um cliente, **When** ele informa um dado em formato
   inválido, **Then** o sistema recusa a atualização, mantém os dados anteriores
   inalterados e exibe o erro de forma estruturada.

---

### User Story 6 - Desativação e reativação de cliente (Priority: P5)

Como tatuadora autenticada, quero desativar um cliente que não atendo mais, sem apagar
seus dados, para manter a listagem do dia a dia limpa sem perder o histórico; e quero
poder reativá-lo explicitamente caso volte a atendê-lo ou tenha desativado por engano.

**Why this priority**: É uma ação de manutenção da base cadastral, usada com menor
frequência que as demais e sem a qual o sistema ainda é plenamente utilizável (o cliente
apenas continuaria aparecendo na listagem).

**Independent Test**: Pode ser testado cadastrando um cliente, desativando-o e
verificando que ele deixa de aparecer na listagem/pesquisa padrão mas sua ficha completa
continua acessível com todos os dados intactos; em seguida reativando-o e verificando
que ele volta a aparecer na listagem padrão, com os mesmos dados de antes da
desativação.

**Acceptance Scenarios**:

1. **Given** um cliente ativo, **When** o usuário desativa esse cliente, **Then** o
   sistema marca o cliente como inativo, sem remover nenhum dado pessoal, de contato,
   anamnese, consentimento ou observação associado.
2. **Given** um cliente recém-desativado, **When** o usuário acessa a listagem padrão de
   clientes, **Then** esse cliente não aparece nos resultados.
3. **Given** um cliente desativado, **When** o usuário acessa diretamente a ficha desse
   cliente, **Then** todos os dados continuam visíveis e íntegros, e o sistema oferece
   a ação explícita de reativar o cliente.
4. **Given** um cliente desativado, **When** o usuário aciona a reativação explícita,
   **Then** o sistema marca o cliente novamente como ativo, sem alterar nem remover
   nenhum dado existente, e ele volta a aparecer na listagem/pesquisa padrão.

---

### Edge Cases

- O que acontece quando o usuário tenta pesquisar clientes com o campo de busca vazio? O
  sistema deve retornar a listagem padrão completa (clientes ativos), sem erro.
- O que acontece quando o usuário tenta desativar um cliente que já está desativado? O
  sistema deve tratar a operação de forma idempotente (permanece inativo), sem erro.
- O que acontece quando o usuário tenta reativar um cliente que já está ativo? O sistema
  deve tratar a operação de forma idempotente (permanece ativo), sem erro.
- O que acontece quando o usuário tenta editar os dados de um cliente já desativado? O
  sistema deve permitir a edição normalmente, mesmo que o cliente não apareça na
  listagem padrão.
- O que acontece quando o usuário tenta acessar a ficha, editar, desativar, reativar ou
  registrar anamnese/consentimento de um `id` de cliente que não existe? O sistema deve
  informar "cliente não encontrado" de forma estruturada, sem expor detalhes internos.
- O que acontece quando o usuário tenta acessar qualquer funcionalidade de clientes sem
  sessão autenticada válida? O sistema deve negar o acesso, reutilizando o mesmo
  comportamento de proteção de rotas da Fase 01.
- O que acontece quando dois clientes diferentes têm o mesmo nome, telefone ou e-mail?
  O sistema deve permitir o cadastro normalmente (sem restrição de unicidade), apenas
  alertando sobre a possível duplicidade antes da confirmação (ver US1, cenários 4 e 5).
- O que acontece se o usuário registrar anamnese/consentimento para um cliente sem
  preencher todos os subcampos? O sistema deve permitir salvar parcialmente (cada campo
  de anamnese/consentimento/observações é individualmente opcional, uma vez que o
  cliente já exista).
- O que acontece se o usuário informar um valor de status de consentimento fora dos
  valores aceitos (ver Regras de Negócio)? O sistema deve recusar a atualização com erro
  estruturado (FR-018).

## Regras de Negócio

**Regras derivadas diretamente dos requisitos fornecidos:**

- Um cliente desativado não pode ser reintroduzido na listagem/pesquisa padrão de
  clientes ativos, exceto por meio de reativação explícita, que o torna novamente
  visível na listagem padrão.
- Desativar um cliente é uma operação reversível do ponto de vista dos dados (nenhum
  dado é apagado) — trata-se de uma alteração de status, não de exclusão.
- O backend é a única autoridade de validação e regras de negócio; toda validação feita
  no frontend é apenas cosmética/UX e deve ser reforçada no backend (Princípio I da
  constitution).
- Nenhum dado de cliente (incluindo anamnese e consentimento) pode ser exposto a
  requisições não autenticadas (Princípio I da constitution).
- Anamnese, consentimento e observações são informações associadas ao cliente, mas
  distintas da ação de "cadastrar" um cliente — podem ser preenchidas no momento do
  cadastro ou posteriormente.
- O identificador do cliente deve ser estável e não pode ser reaproveitado/alterado de
  forma a impedir relacionamentos futuros com tatuagens, sessões, financeiro, fotos e
  lembretes.
- Nome completo, telefone, WhatsApp e e-mail NÃO possuem restrição de unicidade entre
  clientes — duplicidade de dados é permitida, pois pessoas diferentes podem
  legitimamente compartilhar esses valores.

**Decisões resolvidas nesta revisão (rodada de esclarecimentos de 2026-09-22):**

1. **Campos obrigatórios no cadastro**: apenas o nome completo é obrigatório. Todos os
   demais dados pessoais (nome social, data de nascimento) e de contato (telefone,
   WhatsApp, e-mail, endereço, cidade, estado) são opcionais — um cliente pode ser
   cadastrado sem nenhum meio de contato. *(resolve o antigo FR-017)*
2. **Modelo de consentimento**: nesta fase existe apenas o consentimento **atual** do
   cliente (um registro por cliente, sobrescrito a cada atualização — sem histórico de
   versões). Os estados válidos do status de consentimento são: `pendente` (ainda não
   coletado), `aceito` (cliente consentiu), `recusado` (cliente não consentiu) e
   `revogado` (cliente havia consentido anteriormente e retirou o consentimento). O
   modelo DEVE ser desenhado (na fase de planejamento técnico) de forma que uma futura
   entidade de atendimento/tatuagem possa vir a ter seu próprio consentimento
   individual, sem exigir redesenho da entidade Cliente — sem implementar essa entidade
   ou qualquer histórico nesta feature. *(resolve o antigo FR-018)*
3. **Reativação**: um cliente desativado PODE ser reativado por ação explícita do
   usuário autenticado; a reativação não altera nem remove nenhum dado existente do
   cliente. *(resolve o antigo FR-019)*
4. **Duplicidade**: nome completo, telefone, WhatsApp e e-mail não possuem restrição de
   unicidade (`UNIQUE`) individual. O sistema não bloqueia automaticamente um cadastro
   por possível duplicidade; em vez disso, alerta o usuário quando identifica uma
   possível duplicidade e aguarda confirmação explícita antes de incluir o cliente.
5. **Pesquisa**: a pesquisa por nome, telefone ou e-mail aceita correspondência parcial
   e é case-insensitive (não diferencia maiúsculas de minúsculas); uma pesquisa vazia
   retorna a listagem padrão de clientes ativos; clientes inativos permanecem fora da
   pesquisa padrão.
6. **Anamnese**: os campos de anamnese representam exclusivamente informações relatadas
   pelo cliente e/ou observadas pela tatuadora, armazenadas como texto; o sistema NÃO
   interpreta, diagnostica, classifica ou emite qualquer julgamento clínico sobre essas
   informações — é responsabilidade humana (da tatuadora) interpretá-las.

**Nota de refinamento (não bloqueante) para o planejamento técnico:**

- O critério exato para identificar uma "possível duplicidade" (item 4) não foi
  detalhado pelo usuário além de "nome, telefone, WhatsApp ou e-mail coincidentes". Esta
  spec assume, como padrão razoável, uma comparação **exata** (após normalização de
  caixa e espaços) por campo — sem correspondência aproximada/fuzzy. Esse critério pode
  ser refinado durante `/speckit-plan` sem impacto no escopo desta feature, já que se
  trata apenas de um alerta não bloqueante (FR-023).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: O sistema DEVE permitir que um usuário autenticado cadastre um novo
  cliente informando, no mínimo, o nome completo; todos os demais campos (nome social,
  data de nascimento, telefone, WhatsApp, e-mail, endereço, cidade, estado) são
  opcionais no momento do cadastro.
- **FR-002**: O sistema DEVE validar, no backend, todos os dados informados no cadastro
  e na edição do cliente (formato de e-mail, formato de telefone/WhatsApp, data de
  nascimento válida, estado (UF) válido, entre outros), independentemente de qualquer
  validação já realizada no frontend.
- **FR-003**: O sistema DEVE permitir listar os clientes cadastrados, exibindo nome,
  telefone/WhatsApp, e-mail, data de cadastro e status (ativo/inativo).
- **FR-004**: A listagem padrão de clientes DEVE exibir somente clientes ativos.
- **FR-005**: O sistema DEVE permitir pesquisar clientes por nome, telefone ou e-mail,
  com correspondência parcial e sem diferenciar maiúsculas de minúsculas, aplicando por
  padrão o mesmo filtro de "somente ativos" da listagem padrão; pesquisa com termo vazio
  DEVE retornar a listagem padrão de clientes ativos.
- **FR-006**: O sistema DEVE permitir visualizar a ficha completa de um cliente,
  contendo dados pessoais, contato, anamnese, consentimento e observações gerais.
- **FR-007**: A ficha completa de um cliente DEVE permanecer acessível por acesso direto
  mesmo quando o cliente estiver desativado, indicando visivelmente seu status.
- **FR-008**: O sistema DEVE permitir editar os dados pessoais e de contato de um
  cliente existente, ativo ou inativo.
- **FR-009**: O sistema DEVE permitir desativar um cliente ativo, sem apagar nenhum dado
  pessoal, de contato, de anamnese, de consentimento ou de observações associado a ele.
- **FR-010**: Um cliente desativado NÃO DEVE aparecer na listagem/pesquisa padrão de
  clientes ativos.
- **FR-011**: O sistema DEVE permitir registrar e editar informações de anamnese
  (alergias informadas, informações sobre pele, informações sobre cicatrização,
  medicamentos informados, outras observações relevantes) associadas a um cliente
  existente, armazenando-as exatamente como informadas, sem qualquer interpretação,
  diagnóstico ou classificação automática pelo sistema.
- **FR-012**: O sistema DEVE permitir registrar e editar informações de consentimento
  (status, data/hora, versão do termo quando aplicável, observação) associadas a um
  cliente existente, representando o estado **atual** do consentimento (sem histórico
  de versões anteriores nesta fase).
- **FR-013**: O sistema DEVE permitir registrar e editar um campo de observações gerais
  em texto livre associado a um cliente existente.
- **FR-014**: Todos os campos de anamnese, consentimento e observações gerais DEVEM ser
  individualmente opcionais no momento do cadastro do cliente, podendo ser preenchidos
  ou atualizados posteriormente.
- **FR-015**: Todas as funcionalidades de clientes (cadastro, listagem, busca, ficha,
  edição, desativação, reativação, anamnese, consentimento, observações) DEVEM exigir
  autenticação válida, reutilizando o mecanismo de sessão já estabelecido na Fase 01;
  requisições sem sessão válida DEVEM ser recusadas (HTTP 401 nas chamadas de API;
  redirecionamento para login nas telas).
- **FR-016**: Erros de validação e de regra de negócio DEVEM ser retornados de forma
  estruturada e consistente, sem expor stack traces, mensagens internas ou detalhes de
  implementação.
- **FR-017**: *(consolidado no FR-001 — apenas nome completo é obrigatório no cadastro)*
- **FR-018**: O campo "status do consentimento" DEVE aceitar exclusivamente os valores
  `pendente`, `aceito`, `recusado` ou `revogado`; qualquer outro valor DEVE ser
  rejeitado com erro de validação estruturado.
- **FR-019**: O sistema DEVE permitir reativar um cliente desativado por ação explícita
  do usuário autenticado, sem alterar nem remover nenhum dado existente do cliente; após
  a reativação, o cliente volta a aparecer na listagem/pesquisa padrão.
- **FR-020**: O identificador de um cliente DEVE ser estável e único, de forma a poder
  ser referenciado por entidades de fases futuras (tatuagens, sessões, financeiro,
  fotos, lembretes) sem exigir redesenho do modelo de dados desta feature. O modelo de
  consentimento DEVE ser projetado para permitir, em fases futuras, associação a uma
  entidade de atendimento/tatuagem (consentimento por tatuagem) e/ou histórico de
  múltiplos consentimentos, sem exigir redesenho da entidade Cliente.
- **FR-021**: O sistema DEVE registrar automaticamente a data/hora de cadastro de cada
  cliente, exibida na listagem.
- **FR-022**: Ao tentar visualizar, editar, desativar, reativar ou registrar
  anamnese/consentimento para um identificador de cliente inexistente, o sistema DEVE
  responder de forma estruturada indicando que o cliente não foi encontrado, sem expor
  detalhes internos.
- **FR-023**: Ao cadastrar um novo cliente, o sistema DEVE verificar se o nome completo,
  telefone, WhatsApp ou e-mail informados coincidem com os de um cliente já existente e,
  em caso positivo, DEVE alertar o usuário sobre a possível duplicidade antes de
  concluir o cadastro; o usuário DEVE poder confirmar a criação mesmo assim, e o sistema
  NÃO DEVE bloquear o cadastro automaticamente apenas por essa coincidência.
- **FR-024**: Nome completo, telefone, WhatsApp e e-mail NÃO DEVEM ter restrição de
  unicidade (`UNIQUE`) no armazenamento — múltiplos clientes podem compartilhar esses
  valores.

### Key Entities

- **Cliente**: entidade central da feature. Representa uma pessoa atendida (ou a ser
  atendida) pela tatuadora. Atributos: dados pessoais (nome completo — obrigatório —,
  nome social/apelido, data de nascimento), dados de contato (telefone, WhatsApp,
  e-mail, endereço, cidade, estado — todos opcionais), status (ativo/inativo) e data de
  cadastro. Nenhum desses atributos possui restrição de unicidade. Projetado para ser
  referenciado por entidades de fases futuras (Tatuagem, Sessão, Financeiro, Foto,
  Lembrete), sem que essas relações sejam implementadas nesta feature.
- **Anamnese**: informações de saúde relatadas pelo cliente/observadas pela tatuadora,
  relevantes para o atendimento, associadas a um cliente. Atributos: alergias
  informadas, informações sobre pele, informações sobre cicatrização, medicamentos
  informados, outras observações relevantes. Armazenada como dado textual, sem qualquer
  processamento, interpretação ou classificação automática.
- **Consentimento**: registro do estado **atual** do consentimento do cliente para o
  atendimento, associado a um cliente. Atributos: status (`pendente`/`aceito`/
  `recusado`/`revogado`), data/hora do consentimento, versão do termo (quando
  aplicável), observação. Modelado como um único registro atual por cliente nesta fase,
  mas projetado para permitir, em fases futuras, associação a uma entidade de
  atendimento/tatuagem e/ou histórico de múltiplos registros, sem redesenho do Cliente.
- **Observação Geral**: campo de texto livre associado a um cliente, para anotações que
  não se encaixam em anamnese ou consentimento.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Um usuário autenticado consegue cadastrar um novo cliente informando
  apenas o nome completo em menos de 1 minuto.
- **SC-002**: 100% dos clientes desativados deixam de aparecer na listagem e na
  pesquisa padrão de clientes ativos, mantendo 100% de seus dados acessíveis pela ficha
  completa; 100% dos clientes reativados voltam a aparecer na listagem padrão com todos
  os dados anteriores intactos.
- **SC-003**: 100% das tentativas de acesso não autenticado às funcionalidades de
  clientes (listar, pesquisar, visualizar, cadastrar, editar, desativar, reativar,
  anamnese, consentimento, observações) são recusadas.
- **SC-004**: 100% das respostas de erro de validação ou de regra de negócio desta
  feature são estruturadas e não expõem stack traces ou detalhes internos.
- **SC-005**: Um usuário autenticado consegue localizar um cliente específico
  pesquisando por um trecho parcial (em qualquer caixa) do nome, telefone ou e-mail em
  menos de 10 segundos.
- **SC-006**: 100% dos dados de anamnese, consentimento e observações registrados
  permanecem corretamente associados ao respectivo cliente após sucessivas edições.
- **SC-007**: 0% dos clientes desativados ou reativados têm qualquer dado pessoal, de
  contato, anamnese, consentimento ou observação removido ou alterado apenas em
  decorrência da mudança de status.
- **SC-008**: 100% das tentativas de cadastro com nome, telefone, WhatsApp ou e-mail
  coincidentes com um cliente existente disparam o alerta de possível duplicidade, sem
  impedir a confirmação do cadastro pelo usuário.

## Requisitos Não Funcionais

- **Segurança e privacidade**: dados de clientes — especialmente anamnese (dados de
  saúde) e consentimento — são dados sensíveis; a feature DEVE seguir integralmente o
  Princípio I da constitution (validação backend, nenhuma exposição de dado sensível a
  usuário não autenticado, nenhum stack trace exposto, preparação para futura adequação
  à LGPD).
- **Separação de responsabilidades**: o frontend NÃO DEVE acessar o banco de dados
  diretamente; toda regra de negócio de clientes DEVE residir no backend (Princípio
  III).
- **Integridade de dados**: a modelagem DEVE ser normalizada e usar constraints/chaves
  estrangeiras no nível do banco quando aplicável, preparando o terreno para os
  relacionamentos futuros com Tatuagem, Sessão, Financeiro, Foto e Lembrete (Princípio
  V), sem implementar essas entidades nesta feature (Princípio VII — Simplicidade
  Incremental).
- **Consistência de interface**: as telas desta feature DEVEM seguir o design system já
  estabelecido no restante do sistema, mantendo consistência visual com o dashboard e a
  tela de login da Fase 01.
- **Contratos de API**: os endpoints de clientes DEVEM seguir o Princípio VIII
  (contratos explícitos de entrada/saída, códigos HTTP apropriados, nenhuma entidade
  interna do banco retornada diretamente).

## Dependências com a Fase 01

- Esta feature DEPENDE do mecanismo de autenticação e sessão já implementado na Fase 01
  (login, sessão segura, proteção de rotas) — nenhuma nova forma de autenticação é
  criada aqui.
- O único usuário autenticado da Fase 01 é quem realiza todas as ações desta feature;
  esta feature não introduz novos tipos de usuário, papéis ou permissões.
- O dashboard da Fase 01 exibe atualmente um card não funcional para "Clientes"; esta
  feature é a que passa a dar funcionalidade real a esse card (fora do escopo desta
  spec definir a integração visual exata do card — isso é uma decisão de planejamento
  técnico/UI, não de requisito de negócio).

## Fora de Escopo

- Cadastro, edição ou histórico de tatuagens e sessões de tatuagem.
- Implementação da entidade de atendimento/tatuagem e de seu próprio consentimento
  individual — apenas a preparação do modelo de Consentimento para suportar essa
  evolução futura está nesta feature (FR-020).
- Upload de fotos e galeria de imagens do cliente.
- Histórico ou controle financeiro do cliente.
- Controle de estoque.
- Agendamento de sessões/atendimentos.
- Lembretes automáticos (ex.: pós-tattoo/aftercare).
- Integração com WhatsApp (o campo "WhatsApp" é apenas um dado de contato de texto,
  sem envio de mensagens).
- Envio de e-mail (o campo "e-mail" é apenas um dado de contato, sem disparo de
  mensagens).
- Suporte a múltiplos usuários ou sistema de permissões/roles — o sistema continua
  single-user, conforme constitution.
- Exclusão definitiva (hard delete) de clientes — apenas desativação/reativação (soft)
  é suportada.
- Histórico auditável de múltiplos eventos de consentimento ao longo do tempo (apenas o
  estado atual é mantido nesta fase — ver FR-012, FR-020).
- Qualquer interpretação, diagnóstico ou classificação automática (incluindo por IA)
  sobre os dados de anamnese — o sistema apenas armazena o que foi informado.
- Campo de documento de identificação (ex.: CPF) — não foi solicitado nos requisitos
  fornecidos e não é assumido nesta spec.
- Bloqueio automático de cadastro por duplicidade — apenas alerta não bloqueante
  (FR-023); um mecanismo de "mesclagem" de clientes duplicados também está fora de
  escopo.

## Assumptions

- O critério de detecção de possível duplicidade (FR-023) compara nome completo,
  telefone, WhatsApp e e-mail por correspondência exata (após normalização de caixa e
  espaços) contra clientes existentes; não há exigência de correspondência
  aproximada/fuzzy nesta fase (ver nota de refinamento em "Regras de Negócio").
- A verificação de duplicidade (FR-023) se aplica no momento do cadastro de um novo
  cliente; não há requisito de reexecutar essa verificação durante a edição de um
  cliente já existente.
- Não há requisito de registrar uma auditoria detalhada de quando/quantas vezes um
  cliente foi desativado e reativado nesta fase — apenas o status atual (ativo/inativo)
  é mantido, consistente com o nível de detalhe já adotado para outras entidades na
  Fase 01.
- A listagem de clientes é paginada seguindo os padrões de UX já estabelecidos no
  restante do sistema, dado o crescimento esperado da base ao longo do tempo (não há
  requisito explícito de um número específico de itens por página).
- O ambiente de execução, a stack tecnológica e o modelo de containerização seguem
  integralmente o que já está definido na constitution do projeto (nenhuma tecnologia
  nova é introduzida por esta feature).
- Esta feature não antecipa nenhuma funcionalidade das Fases 03 a 07 do roadmap; apenas
  garante que o identificador e a modelagem do Cliente (incluindo o Consentimento) não
  impeçam esses relacionamentos futuros (Princípio VII da constitution).
