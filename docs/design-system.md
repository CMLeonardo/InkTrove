# InkTrove — Design System

**Versão:** 1.0.0  
**Status:** Oficial  
**Data:** 2026-09-20  
**Projeto:** InkTrove  
**Escopo:** Identidade visual, UI e regras de apresentação do MVP e das futuras fases.

---

## 1. Objetivo

Este documento define a identidade visual oficial do InkTrove e deve ser utilizado como fonte de verdade para a implementação das interfaces da aplicação.

O Design System deve garantir:

- consistência visual entre todas as telas;
- identidade própria para o InkTrove;
- boa legibilidade e acessibilidade;
- aparência profissional sem perder a relação com o universo artístico da tatuagem;
- reutilização de componentes e tokens visuais;
- evolução incremental sem criação de estilos conflitantes.

Este documento complementa a **Constitution** e as **Specifications** do projeto.

### Hierarquia de referência

```text
Constitution
    ↓
Specifications
    ↓
Design System
    ↓
Implementation
```

A implementação não deve criar uma identidade visual paralela ao Design System.

---

# 2. Direção Visual

## 2.1 Conceito

A identidade do InkTrove combina:

- **Dark Cinematic**
- **Refined**
- **Minimal**
- elementos artísticos pontuais

A interface deve transmitir simultaneamente:

- profissionalismo;
- organização;
- sofisticação;
- criatividade;
- tecnologia;
- relação com arte e tatuagem.

O sistema não deve parecer um software administrativo genérico e também não deve parecer exclusivamente um site de estúdio de tatuagem.

A interface deve priorizar o conteúdo e permitir que fotografias das tatuagens tenham destaque.

## 2.2 Princípio visual

> **Minimalismo na interface, personalidade na identidade e protagonismo no trabalho artístico.**

Evitar excesso de:

- gradientes;
- sombras;
- animações;
- elementos decorativos;
- cores;
- bordas chamativas;
- efeitos de glassmorphism;
- elementos gráficos que prejudiquem a leitura.

---

# 3. Logo

## 3.1 Logo oficial

O logo oficial do InkTrove é o **morcego fornecido pelo proprietário do projeto**.

A arte original deve ser preservada.

Arquivo de referência:

```text
logo_morcego.png
```

O arquivo deve ser incorporado ao projeto como um ativo oficial da aplicação, preferencialmente em uma estrutura equivalente a:

```text
public/
└── brand/
    └── logo-morcego.png
```

## 3.2 Regras

O logo:

- não deve ser redesenhado sem decisão explícita;
- não deve ter sua forma estrutural alterada;
- não deve ser distorcido;
- não deve ser rotacionado;
- não deve receber filtros decorativos;
- não deve ser aplicado sobre fundos que comprometam sua leitura;
- deve manter área de respiro adequada.

São permitidas adaptações técnicas para diferentes contextos de aplicação, desde que a forma original seja preservada.

## 3.3 Versão principal

A aplicação principal é:

```text
Morcego branco
+
Fundo preto/grafite
```

## 3.4 Versão para fundo claro

Quando utilizado em fundo claro, pode ser utilizada uma versão escura/monocromática do mesmo símbolo, preservando sua forma original.

## 3.5 Aplicações

O logo pode aparecer em:

- sidebar;
- tela de login;
- favicon;
- cabeçalho;
- página de autenticação;
- carregamento inicial;
- documentos ou materiais visuais futuros.

O logo não deve aparecer repetidamente em uma mesma área sem necessidade.

---

# 4. Paleta de Cores

## 4.1 Cores principais

| Token | Hex | Uso |
|---|---|---|
| `--color-background` | `#0D0D0D` | Fundo principal |
| `--color-surface` | `#151515` | Superfícies secundárias |
| `--color-card` | `#1C1C1C` | Cards e componentes elevados |
| `--color-border` | `#2A2A2A` | Bordas e divisores |
| `--color-text-primary` | `#F2F2F2` | Texto principal |
| `--color-text-secondary` | `#A3A3A3` | Texto secundário |
| `--color-primary` | `#520d1d` | Ações e elementos principais |
| `--color-primary-hover` | `#751e33` | Estado hover da cor primária |

## 4.2 Cores semânticas

| Token | Hex | Uso |
|---|---|---|
| `--color-success` | `#4CAF7D` | Sucesso |
| `--color-error` | `#D9534F` | Erros e ações destrutivas |
| `--color-warning` | `#D6A84F` | Alertas e atenção |

As cores semânticas devem ser usadas de forma contextual e não como elementos decorativos.

## 4.3 Regras de uso

A maior parte da interface deve permanecer em:

```text
Preto
↓
Grafite
↓
Cinza
↓
Branco
```

O vinho profundo deve funcionar como **cor de destaque**, e não como preenchimento dominante de toda a interface.

Não utilizar a cor primária em todos os elementos simultaneamente.

---

# 5. Tipografia

## 5.1 Fonte de interface

**Inter**

Uso:

- menus;
- formulários;
- botões;
- tabelas;
- informações de clientes;
- valores;
- mensagens;
- labels;
- textos auxiliares.

## 5.2 Fonte de destaque

**DM Serif Display**

Uso controlado para:

- nome InkTrove;
- títulos de destaque;
- algumas áreas editoriais;
- elementos de identidade.

A fonte de destaque não deve substituir a Inter em elementos funcionais.

## 5.3 Hierarquia tipográfica

Referência inicial:

| Elemento | Tamanho | Peso |
|---|---:|---:|
| Display | 40–48px | 600 |
| H1 | 32px | 600 |
| H2 | 24px | 600 |
| H3 | 20px | 600 |
| Body | 16px | 400 |
| Small | 14px | 400 |
| Caption | 12px | 400 |

Os valores podem sofrer pequenos ajustes conforme a tela, desde que a hierarquia seja preservada.

---

# 6. Espaçamento

O sistema utiliza uma escala baseada em múltiplos de 4px.

```text
4px
8px
12px
16px
24px
32px
48px
64px
```

## 6.1 Uso recomendado

- `4px`: ajustes mínimos;
- `8px`: distância entre elementos relacionados;
- `12px`: padding interno pequeno;
- `16px`: padding padrão;
- `24px`: separação entre grupos;
- `32px`: separação entre seções;
- `48px`: grandes áreas de respiro;
- `64px`: espaçamento estrutural.

Evitar valores arbitrários quando um valor da escala atende à necessidade.

---

# 7. Bordas e Radius

## 7.1 Border radius

| Componente | Radius |
|---|---:|
| Input | 8px |
| Button | 8px |
| Card | 12px |
| Imagem | 10–12px |
| Modal | 16px |

## 7.2 Bordas

Cor padrão:

```text
#2A2A2A
```

As bordas devem ser discretas.

Não utilizar bordas fortes em todos os componentes.

---

# 8. Sombras

O Design System privilegia contraste entre superfícies em vez de sombras intensas.

Preferência:

```text
background
    ↓
surface
    ↓
card
```

Sombras podem ser utilizadas em:

- modais;
- menus flutuantes;
- popovers;
- elementos que precisam claramente de elevação.

Evitar sombras excessivas em cards comuns.

---

# 9. Ícones

## 9.1 Biblioteca

Utilizar:

**Lucide Icons**

## 9.2 Estilo

Preferência:

- outline;
- simples;
- consistente;
- sem preenchimentos desnecessários;
- sem mistura de bibliotecas de ícones na mesma interface.

## 9.3 Tamanhos

Referência:

```text
16px → elementos compactos
20px → interface padrão
24px → navegação/destaque
```

Ícones devem complementar o texto e não substituir labels importantes sem necessidade.

---

# 10. Botões

## 10.1 Primário

Usado para a principal ação da tela.

Características:

```text
Background: #520d1d
Hover:      #751e33
Texto:      #F2F2F2
Radius:     8px
```

Exemplo:

```text
┌──────────────────────┐
│ + Nova tatuagem      │
└──────────────────────┘
```

## 10.2 Secundário

Usado para ações complementares.

Características:

```text
Background: transparente/grafite
Border:     #2A2A2A
Texto:      #F2F2F2
Radius:     8px
```

## 10.3 Destrutivo

Utilizar `--color-error` somente para ações destrutivas ou estados de erro.

Exemplos:

- excluir;
- remover;
- cancelar operação irreversível.

---

# 11. Inputs e Formulários

Inputs devem ser simples, legíveis e consistentes.

Estrutura:

```text
Label

┌──────────────────────────────────┐
│ Valor                            │
└──────────────────────────────────┘

Texto auxiliar ou erro
```

## 11.1 Estado padrão

```text
Background: #151515
Border:     #2A2A2A
Texto:      #F2F2F2
```

## 11.2 Estado de foco

O foco deve ser visualmente evidente.

Utilizar a cor primária:

```text
#520d1d
```

## 11.3 Estado de erro

Utilizar:

```text
#D9534F
```

A mensagem de erro deve explicar o problema sem expor informações internas.

---

# 12. Cards

Cards devem funcionar como superfícies de organização.

Características:

```text
Background: #1C1C1C
Border:     #2A2A2A
Radius:     12px
```

Evitar excesso de cards aninhados.

## 12.1 Cards de indicadores

Exemplo:

```text
CLIENTES

128

+8 este mês
```

Os números podem receber maior destaque tipográfico.

---

# 13. Sidebar

A navegação principal utilizará uma sidebar no desktop.

Estrutura conceitual:

```text
┌─────────────────────┐
│      INKTROVE       │
│                     │
│  ⌂ Dashboard        │
│                     │
│  CLIENTES           │
│  ○ Clientes         │
│                     │
│  TRABALHOS          │
│  ○ Tatuagens        │
│  ○ Galeria          │
│                     │
│  GESTÃO             │
│  ○ Financeiro       │
│  ○ Estoque          │
│                     │
│  ○ Configurações    │
└─────────────────────┘
```

## 13.1 Estado ativo

A opção ativa deve apresentar:

- destaque sutil;
- fundo relacionado à cor primária;
- texto de alto contraste;
- ícone consistente.

O destaque não deve dominar visualmente a sidebar.

---

# 14. Layout

## 14.1 Desktop

Estrutura padrão:

```text
┌───────────────┬─────────────────────────────┐
│               │                             │
│   SIDEBAR     │        CONTEÚDO             │
│               │                             │
│               │                             │
└───────────────┴─────────────────────────────┘
```

A sidebar deve permanecer consistente entre as áreas autenticadas.

## 14.2 Header

O conteúdo principal pode possuir um header contextual contendo:

- título da página;
- descrição opcional;
- ação principal;
- perfil/estado da sessão quando aplicável.

## 14.3 Conteúdo

O conteúdo deve possuir largura controlada para evitar linhas excessivamente longas.

Utilizar grids e flex layouts conforme a natureza da informação.

---

# 15. Responsividade

O sistema deve ser responsivo.

## 15.1 Desktop

Sidebar completa.

```text
[ SIDEBAR ] [ CONTEÚDO ]
```

## 15.2 Tablet

Sidebar pode ser reduzida para navegação compacta.

```text
[ ÍCONES ] [ CONTEÚDO ]
```

## 15.3 Mobile

A sidebar deve se transformar em navegação móvel.

```text
┌─────────────────────────┐
│ ☰  INKTROVE          👤 │
├─────────────────────────┤
│                         │
│       CONTEÚDO          │
│                         │
└─────────────────────────┘
```

A prioridade é preservar:

- navegação;
- legibilidade;
- formulários;
- ações principais;
- visualização das fotos.

---

# 16. Dashboard

O Dashboard deve ser objetivo e funcionar como ponto inicial da aplicação.

Estrutura:

```text
Bom dia, [nome]

Resumo do seu estúdio.

┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐
│Clientes │ │Tattoos  │ │Financeiro│ │Sessões │
└─────────┘ └─────────┘ └─────────┘ └─────────┘

Trabalhos recentes

┌────────┐ ┌────────┐ ┌────────┐
│        │ │        │ │        │
│ Tattoo │ │ Tattoo │ │ Tattoo │
│        │ │        │ │        │
└────────┘ └────────┘ └────────┘
```

Na fase de autenticação do MVP, os cards referentes a funcionalidades futuras devem permanecer **visuais e não funcionais**, conforme definido na Spec 001.

---

# 17. Galeria

A Galeria possui tratamento visual diferente de áreas administrativas.

O objetivo é dar protagonismo às fotografias.

Preferir:

- grid de imagens;
- proporções consistentes;
- filtros discretos;
- informações resumidas;
- visualização ampliada;
- espaço generoso para as fotos.

Exemplo:

```text
┌──────────┐ ┌──────────┐ ┌──────────┐
│          │ │          │ │          │
│  FOTO    │ │  FOTO    │ │  FOTO    │
│          │ │          │ │          │
├──────────┤ ├──────────┤ ├──────────┤
│Blackwork │ │Fine Line │ │  Anime   │
└──────────┘ └──────────┘ └──────────┘
```

A interface não deve competir visualmente com o trabalho artístico.

---

# 18. Tela de Login

A tela de login deve representar a identidade visual do InkTrove sem excesso de elementos.

Direção:

```text
        [ MORCEGO ]

         INKTROVE

    Gestão artística

┌───────────────────────────┐
│ E-mail                    │
└───────────────────────────┘

┌───────────────────────────┐
│ Senha                     │
└───────────────────────────┘

┌───────────────────────────┐
│          Entrar           │
└───────────────────────────┘
```

Características:

- fundo `#0D0D0D`;
- logo do morcego em destaque;
- tipografia limpa;
- botão primário vinho;
- formulário centralizado;
- sem elementos desnecessários.

A tela deve manter o comportamento funcional definido na **Spec 001**.

---

# 19. Animações e Transições

Animações devem ser discretas.

Preferir transições curtas para:

- hover;
- foco;
- abertura de modal;
- mudança de estado;
- navegação.

Evitar:

- animações permanentes;
- elementos piscando;
- movimentos excessivos;
- transições que atrasem ações.

Referência:

```text
150ms – 250ms
```

---

# 20. Acessibilidade

A identidade visual não deve prejudicar acessibilidade.

Obrigatório considerar:

- contraste suficiente entre texto e fundo;
- foco de teclado visível;
- labels associados aos inputs;
- estados de erro identificáveis também por texto;
- não depender apenas de cor para comunicar estado;
- áreas clicáveis adequadas;
- navegação por teclado;
- texto legível em diferentes tamanhos.

---

# 21. Imagens e Fotografia

As fotografias das tatuagens são conteúdo de primeira classe.

A interface deve:

- preservar proporções;
- evitar distorção;
- utilizar `object-fit` adequado;
- permitir visualização ampliada quando necessário;
- manter boa resolução;
- evitar filtros automáticos que alterem a aparência da tatuagem.

As imagens devem representar o trabalho real sem tratamento visual que possa modificar a percepção das cores ou qualidade da tatuagem.

---

# 22. Tom Visual

O InkTrove deve parecer:

```text
Profissional
     +
Artístico
     +
Moderno
     +
Minimalista
     +
Sofisticado
```

Não deve parecer:

```text
Sistema corporativo genérico
        ou
Site de tatuagem excessivamente temático
```

---

# 23. Tokens CSS de referência

A implementação deve centralizar os valores visuais em tokens.

Exemplo conceitual:

```css
:root {
  --color-background: #0D0D0D;
  --color-surface: #151515;
  --color-card: #1C1C1C;
  --color-border: #2A2A2A;

  --color-text-primary: #F2F2F2;
  --color-text-secondary: #A3A3A3;

  --color-primary: #520d1d;
  --color-primary-hover: #751e33;

  --color-success: #4CAF7D;
  --color-error: #D9534F;
  --color-warning: #D6A84F;

  --radius-input: 8px;
  --radius-button: 8px;
  --radius-card: 12px;
  --radius-modal: 16px;

  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 24px;
  --space-6: 32px;
  --space-7: 48px;
  --space-8: 64px;
}
```

Os componentes devem consumir esses tokens em vez de espalhar valores visuais arbitrários pelo código.

---

# 24. Regras para implementação com IA

Ao utilizar Claude Code, Gemini CLI ou outra ferramenta de IA:

1. Consultar este Design System antes de criar componentes visuais.
2. Não criar novas cores sem justificativa.
3. Não criar novas fontes sem atualização deste documento.
4. Não introduzir outra biblioteca de ícones sem decisão explícita.
5. Reutilizar componentes existentes quando possível.
6. Respeitar os tokens visuais.
7. Manter consistência entre telas.
8. Não adicionar elementos decorativos apenas para preencher espaço.
9. Priorizar legibilidade e conteúdo.
10. Alterações estruturais na identidade visual devem atualizar este documento antes da implementação.

---

# 25. Relação com o SDD

O Design System é uma referência transversal para as Specifications.

Uma Specification que introduza uma nova interface deve respeitar este documento.

Quando uma funcionalidade exigir uma necessidade visual ainda não contemplada:

```text
Nova necessidade visual
        ↓
Avaliar Design System
        ↓
Reutilizar padrão existente
        ↓
Se necessário, atualizar Design System
        ↓
Atualizar Specification
        ↓
Implementar
```

Não devem ser criados padrões visuais isolados dentro de uma feature sem necessidade.

---

# 26. Evolução

Este Design System é deliberadamente simples para o MVP.

Novos componentes, estados e padrões devem ser adicionados conforme as necessidades reais do produto surgirem.

Não antecipar padrões para funcionalidades ainda fora do escopo.

Qualquer alteração significativa deve:

- atualizar a versão do documento;
- registrar a mudança;
- verificar impacto nas telas existentes;
- manter compatibilidade visual com o restante do sistema.

---

# 27. Resumo da Identidade

```text
INKTROVE

Logo:
Morcego oficial fornecido pelo projeto

Direção:
Dark + Light
Dark como modo inicial

Personalidade:
Minimalista + Artística + Premium

Cores:
#0D0D0D
#151515
#1C1C1C
#2A2A2A
#F2F2F2
#A3A3A3
#520d1d
#751e33

Tipografia:
Inter
DM Serif Display

Ícones:
Lucide Outline

Radius:
8px / 12px / 16px

Espaçamento:
Escala de 4px

Layout:
Sidebar + conteúdo

Galeria:
Visual e orientada à fotografia

Princípio:
Minimalismo na interface,
personalidade na identidade,
protagonismo no trabalho artístico.
```

---

**Documento:** `design-system.md`  
**Versão:** `1.0.0`
