# Plano de Formação 2027 — AI Engineer (PWA + Sync Tailscale)

Painel pessoal **offline-first** (PWA instalável no Windows e no celular) para planejar, acompanhar e auditar um roadmap anual de **400 horas** focado em **Engenharia de IA**, com base sólida em Engenharia de Software e Backend Python.

**Python 3 (stdlib)** · **Zero dependências externas** · **PWA Offline-First** · **Sync privado via Tailscale HTTPS** · **Custo R$ 0**

---

## 1. Visão Geral

O projeto nasceu para transformar um plano de estudos técnico em um sistema leve, privado e fácil de manter no dia a dia:

- **Roadmap progressivo de 400h** dividido em **7 trilhas (`T1–T7`)**:
  - `T1` — Python Avançado & Engenharia de Software (`66h`)
  - `T2` — Matemática Aplicada & Machine Learning Clássico (`64h`)
  - `T3` — Deep Learning — conceito + 1 experimento PyTorch (`22h`)
  - `T4` — LLM Engineering & Generative AI (`76h`)
  - `T5` — RAG & Sistemas Inteligentes — `pgvector` manual → LangChain + Ragas (`60h`)
  - `T6` — Agentes de IA com LangGraph + OWASP LLM 2026 (`44h`)
  - `T7` — MLOps & Infraestrutura de baixo custo (`44h`)
  - Transversal — Carreira & Entrevistas (`24h`)
- **5 projetos práticos (`P0–P4`)** + 1 vitrine opcional (`V1`), cada um com requisitos, etapas, testes, ADRs, critérios objetivos de conclusão (*DoD*) e *trade-offs* arquiteturais.
- **Matriz verificável `25 × 4`**: 25 competências em 4 níveis (*Conceito, Implementar, Profissional e Entrevista*) — assistir aula não conta, apenas evidência real (código, teste verde, PR, ADR, eval ou explicação oral).
- **Edição visual em PDF** (`plano_ai_engineer_2027.pdf`, 13 páginas A4) com capa gráfica, Gantt das 5 fases, cronograma mensal e 5 fichas imprimíveis.
- **100% local e privado**: nenhum banco pago, nenhuma nuvem pública e zero envio de dados para terceiros.

---

## 2. Arquitetura & Fluxo de Sincronização

```mermaid
flowchart LR
  PC["PC (PWA / Navegador)<br/>Service Worker + localStorage"]
  MOB["Celular (PWA Offline-First)<br/>Service Worker + localStorage"]
  TS["Tailscale Serve<br/>Túnel HTTPS privado (.ts.net)"]
  SRV["server.py<br/>ThreadingHTTPServer<br/>127.0.0.1:18765"]
  DB["dados_progresso.json<br/>Gravação atômica + Lock<br/>Conflito 409 (updatedAt)"]

  PC <-->|"HTTPS privado"| TS
  MOB <-->|"HTTPS privado"| TS
  TS <-->|"Proxy local HTTP"| SRV
  SRV <-->|"GET / PUT /api/state"| DB
```

- **Sem internet ou com o PC desligado:** o Service Worker carrega o app do cache e as alterações ficam salvas no `localStorage` do dispositivo (`Offline · sync pendente`).
- **Quando a conexão volta:** o cliente compara `updatedAt` com o servidor (`GET /api/state`), baixa atualizações mais recentes ou envia as pendentes (`PUT /api/state`) com debounce de `450ms`.

---

## 3. Manual de Cada Tela

### Barra Lateral *(Navegação, Ações Globais & Status de Sync)*

- **Menu de navegação:** alterna entre as 7 telas do painel mantendo tudo salvo automaticamente.
- **`⬇ Instalar como App (PWA)`:** aparece automaticamente quando o app é aberto via `http:`/`https:` em um navegador compatível e permite instalar o sistema como aplicativo standalone.
- **`↻ Sincronizar agora`:** visível em modo servidor (`http:`/`https:`); dispara na hora a sincronização bidirecional com `/api/state`.
- **`◐ Alternar Claro / Escuro`:** troca entre os temas escuro e claro (também atualiza a cor da barra superior do PWA via `theme-color`).
- **`↓ Exportar Backup (.json)`:** baixa uma cópia completa do estado atual (`backup_plano_ai_engineer_2027.json`).
- **`↑ Importar Backup (.json)`:** restaura um arquivo `.json` exportado anteriormente e sobrescreve o servidor com `force: true`.
- **`⎙ Imprimir / Salvar PDF`:** abre a impressão do navegador com layout otimizado (exibe todas as abas limpas para impressão ou exportação em PDF).
- **`↺ Limpar progresso`:** pede confirmação, apaga todo o progresso salvo (mantendo apenas o tema escolhido) e envia `force: true` ao servidor.
- **Indicador de status no rodapé:**
  - `Salvo localmente às HH:MM` — modo `file:///` (sem servidor de sync).
  - `Salvando…` — alteração gravada no `localStorage`, aguardando envio (`debounce` de `450ms`).
  - `Sincronizado ✓ HH:MM` — estado idêntico entre dispositivo e servidor.
  - `Atualizado do servidor ✓ HH:MM` — o servidor tinha versão mais recente (`409 Conflict`) e o painel atualizou sem perda de dados.
  - `Offline · sync pendente` — sem acesso ao servidor, mas com alterações locais aguardando envio.
  - `Offline · modo cache` — sem acesso ao servidor e sem alterações pendentes.

### 3.1. `◈ Visão Geral` *(Painel de Comando)*

- **Finalidade:** tela somente leitura que consolida automaticamente o progresso preenchido nas outras 6 abas.
- **4 cards de KPI:**
  - `Trilhas & Cursos` — percentual e contagem de tópicos e cursos marcados.
  - `Projetos (P0–P4)` — quantidade concluída (`0 / 5`) e total de critérios *DoD* atingidos.
  - `Domínio (N1–N4)` — percentual e contagem dos `100` checkboxes verificáveis.
  - `Horas Registradas` — soma automática das sessões lançadas frente à meta anual (`400h`).
- **Blocos informativos:**
  - **Datas Críticas de 2027:** linha do tempo com janelas obrigatórias (provas, compromissos, mudança, prazo regulatório e marco de portfólio).
  - **iFood GenAI (`Publicado × Plano`):** separa requisitos públicos da vaga das recomendações técnicas do plano.
  - **Estratégia de Custo Zero / Mínimo:** resumo de ferramentas locais, GPUs gratuitas (`Kaggle T4×2` / `Colab Free`), APIs gratuitas e créditos estudantis (`GCP` / `AWS`).
  - **Resumo das 7 Trilhas:** 7 cards clicáveis que levam direto para `Trilhas & Cursos` já filtrada na trilha selecionada.

### 3.2. `▤ Trilhas & Cursos`

- **Controles:**
  - **Chips de filtro (`Todas`, `T1–T7`):** isola rapidamente uma trilha específica.
  - **Campo de busca:** filtra em tempo real por nome de tópico, curso ou ferramenta.
- **Dentro de cada card de trilha:**
  - **Base já dominada** *(não repetir do zero)* e **Fora de 2027** *(cortes explícitos para evitar excesso de escopo)*.
  - **Checkboxes de tópicos:** cada item traz o nível exigido (`C` Conceito · `I` Implementar · `P` Profissional · `E` Entrevista).
  - **Checkboxes e links de fontes gratuitas:** acesso direto para documentações e cursos verificados.
- **Boa prática:** marcar um curso aqui registra estudo; o domínio real é validado com evidência na aba **`Domínio (25×4)`**.

### 3.3. `◷ Cronograma & Rotina`

- **Roadmap Visual das 5 Fases:** tabela Gantt (`Jan–Dez/2027`) mostrando a sobreposição planejada entre `F1 Fundamentos`, `F2 ML & Deep Learning`, `F3 LLMs, GenAI & RAG`, `F4 Agentes (LangGraph)` e `F5 Produção & Carreira`.
- **Cronograma Mensal (`400h`):** distribuição exata mês a mês por trilha (`T1–T7` + `Carreira`), com:
  - Campo editável **`Real (h)`** para lançar o total efetivamente estudado em cada mês.
  - **Barra de progresso** individual e badge totalizador no cabeçalho (`Planejado: 400h · Real: Xh`).
- **Distribuição Semanal (Blocos Relativos):** alterna entre os 3 modos de rotina — **`M1 Provas (4h)`**, **`M3 Mudança (4h30)`** e **`M4 Cruzeiro (8–12h)`** — sem inventar horários fixos.
- **Ciclo de 8 Passos & Sinergia Estácio:** resumo prático de como distribuir teoria, implementação sem IA, projeto, revisão em voz alta e exercícios durante a semana.

### 3.4. `⬡ Projetos (P0–P4)`

- **Cards expansíveis:** clique em qualquer projeto (`P0–P4` + `V1` opcional) para abrir os 9 blocos completos de engenharia: *Objetivo*, *Requisitos técnicos*, *Pré-requisitos*, *Etapas*, *Testes*, *Documentação*, *Publicação no GitHub*, *Decisões / Trade-offs* e *Critérios de Conclusão (DoD)*.
- **Controles editáveis por projeto:**
  - **Status:** `Backlog`, `Em andamento`, `Finalizado` (ou `Congelado` na vitrine `V1`).
  - **Horas reais:** registro acumulado específico do projeto.
  - **Link do repositório no GitHub:** salvo junto ao card para acesso rápido.
  - **Checklist *DoD* (6 critérios):** acompanhe objetivamente o que falta para encerrar o projeto; na `Visão Geral`, um projeto conta como concluído ao atingir **`6/6`** critérios ou status **`Finalizado`**.

### 3.5. `◎ Entrevistas & iFood`

- **Roteiro STAR:** exemplo estruturado baseado na referência do programa GenAI + campo de texto livre (`Suas anotações STAR pessoais`) salvo automaticamente para rascunhar histórias reais.
- **Entrevista Automatizada por IA & Prontidão:** dicas diretas para respostas de `60–120s` seguidas do checklist interativo de prontidão (`8/8 Plano B Backend` e `10/10 AI Engineer`).
- **Os 10 Pilares Paralelos (`Q1–Q4`):** evolução trimestral de DSA, Python, SQL, resolução de problemas, fundamentos de ML/LLMs, *System Design*, pitch, STAR e inglês técnico.
- **Fontes Gratuitas — Trilha 8:** checklist clicável com links diretos dos materiais de preparação para entrevistas.

### 3.6. `✓ Domínio (25×4)`

- **Controles:** chips de filtro por trilha (`T1–T7`) e contador global no topo (`0 / 100 checkboxes`).
- **Matriz das 25 competências:**
  - Checkboxes **`N1` (Conceito)**, **`N2` (Implementar)**, **`N3` (Profissional)** e **`N4` (Entrevista)** para cada competência.
  - Campo **`Evidência (PR, teste, ADR, data)`:** registre a prova concreta que justifica a marcação.
  - Botão **`Critérios`:** expande uma linha de detalhes mostrando exatamente o que precisa ser cumprido em cada um dos 4 níveis.
- **Regra do sistema:** assistir aula ou copiar código gerado por IA não conta para avançar nível.

### 3.7. `✎ Registro & KPIs`

- **Formulário `Lançar Sessão de Estudo`:**
  - Campos: **`Data`**, **`Trilha / Projeto`** (10 frentes: `T1/P0`, `T2/P1`, `T3 (DL)`, `T4 (LLMs)`, `T5/P2`, `T6/P3`, `T7/P4`, `V1 Vitrine`, `Carreira/DSA` e `Estácio (sep.)`), **`Horas`** (múltiplos de `0.25h`, de `0.25` a `12`) e **`O que estudou / entregou`**.
  - Checkbox **`Feito sem IA geradora de código`:** marca sessões de fundamento autônomo.
  - **Botão `+ Adicionar`:** grava a sessão no histórico, atualiza o badge **`Total lançado`** e soma automaticamente no card **`Horas Registradas`** da `Visão Geral`.
- **Histórico de sessões:** tabela listando cada entrada com coluna **`Sem IA?`** e botão para excluir o lançamento.
- **Autodiagnóstico da Semana 1 (60 min, sem IA):** checklist inicial para validar a base antes de iniciar os cursos.
- **Indicadores de Evolução (`KPIs 2027`):** tabela editável com valor atual, meta anual e barra de progresso automática (incluindo teto invertido para acompanhar o gasto cloud).

---

## 4. Estrutura do Projeto

```text
plano-ai-engineer-2027/
├── index.html                   # App PWA completo (HTML + CSS + JS puro)
├── manifest.webmanifest         # Metadados do PWA (nome, tema, modo standalone, ícones)
├── sw.js                        # Service Worker offline-first (não cacheia /api/*)
├── server.py                    # Servidor HTTP local + API de sync (somente stdlib)
├── iniciar_pwa_local.bat        # Launcher rápido no Windows (sobe o servidor e abre o navegador)
├── iniciar_servidor_oculto.vbs  # Inicia server.py sem janela via pythonw.exe (--quiet)
├── icons/
│   ├── icon.svg                 # Ícone vetorial (fonte)
│   ├── icon-192.png             # Ícone PNG 192×192
│   └── icon-512.png             # Ícone PNG 512×512 (any maskable)
├── plano_ai_engineer_2027.pdf   # Edição visual imprimível do plano (13 páginas A4)
├── .gitignore                   # Ignora dados_progresso.json, backups e caches locais
└── README.md                    # Este manual
```

> **Nota:** `dados_progresso.json` é criado automaticamente no primeiro salvamento via `server.py` e está no `.gitignore` para não expor seu progresso pessoal em repositórios públicos.

---

## 5. Como Executar

### Requisitos
- **Python 3.10+** instalado e no `PATH` (nenhum `pip install` é necessário).
- Navegador moderno (Chrome, Edge ou Safari) para instalar como PWA.

### Modo 1 — Arquivo local simples (offline, sem sync)
Dê duplo clique em `index.html`. Tudo funciona direto via `file:///` e fica salvo no `localStorage` daquele navegador (o registro do Service Worker e a API de sync ficam desabilitados automaticamente nesse modo para evitar erros).

### Modo 2 — Servidor local + PWA instalável
No Windows, dê duplo clique em **`iniciar_pwa_local.bat`**, ou execute pelo terminal na pasta do projeto:

```powershell
python server.py --host 127.0.0.1 --port 18765 --open
```

- **Flags suportadas:**
  - `--host` (padrão `127.0.0.1`): endereço de escuta local.
  - `--port` (padrão `18765`): porta HTTP.
  - `--open`: abre o navegador automaticamente (usa a URL HTTPS do Tailscale se ativa para a porta, ou `http://127.0.0.1:18765/`).
  - `--quiet`: encerra silenciosamente com código `0` se o servidor já estiver rodando (usado pelo `iniciar_servidor_oculto.vbs`).

---

## 6. Sincronização Privada PC ↔ Celular com Tailscale *(Opcional · R$ 0)*

Como navegadores móveis exigem **HTTPS** para instalar PWAs e ativar Service Workers, você pode expor o `server.py` **apenas dentro da sua rede privada** usando o plano gratuito do [Tailscale](https://tailscale.com/).

1. Instale o Tailscale no PC e no celular (logados na mesma conta).
2. No painel administrativo do Tailscale (**DNS**), habilite **MagicDNS** e **HTTPS Certificates**.
3. No PC, publique a porta local via proxy HTTPS privado (salvo em segundo plano mesmo após reiniciar):
   ```powershell
   tailscale serve --bg 18765
   ```
   *(Na primeira execução, o Tailscale pode exibir um link para habilitar o recurso `Serve` na sua tailnet.)*
4. Confirme o mapeamento:
   ```powershell
   tailscale serve status
   ```
5. Com o `server.py` rodando, abra `https://<sua-maquina>.<sua-tailnet>.ts.net/` no PC e no celular e clique em **⬇ Instalar como App (PWA)** (no Safari/iOS: *Compartilhar → Adicionar à Tela de Início*).

### Iniciar o servidor invisível junto com o Windows *(Opcional)*
1. Pressione `Win + R`, digite `shell:startup` e pressione **Enter**.
2. Crie um atalho na pasta que abrir apontando para:
   - **Destino:** `C:\Windows\System32\wscript.exe "C:\caminho\para\iniciar_servidor_oculto.vbs"`
   - **Iniciar em:** `C:\caminho\para\plano-ai-engineer-2027`

Assim, ao ligar o PC, o `server.py` sobe silenciosamente em segundo plano (sem duplicar instância graças a `--quiet`) e o túnel do Tailscale permanece ativo via `--bg`.

---

## 7. API Local & Segurança (`server.py`)

| Método e Rota | Descrição | Respostas |
| :--- | :--- | :--- |
| `GET /api/health` | Verifica se o servidor está ativo | `200` `{"ok": true, "app": "plano-ai-engineer-2027"}` |
| `GET /api/state` | Lê o último estado salvo em disco | `200` `{"exists": bool, "updatedAt": int, "state": dict \| null}` |
| `PUT /api/state` *(ou `POST`)* | Grava `{updatedAt, state, force?}` de forma atômica | `200` salvo · `400` payload inválido · `409` conflito (servidor mais novo) · `413` acima de `2 MiB` |

### Medidas de segurança implementadas
- **Escuta restrita a `127.0.0.1`:** o servidor Python não fica exposto diretamente na rede local nem na internet; apenas o proxy HTTPS privado do Tailscale o acessa.
- **Gravação atômica e thread-safe:** uso de `threading.Lock()`, escrita em arquivo temporário (`dados_progresso.json.tmp`) e troca atômica via `os.replace()`.
- **Proteção contra sobrescrita (`409 Conflict`):** se o servidor possuir `updatedAt` mais recente e `force` não for `true`, devolve o estado do servidor para o cliente atualizar sem perder alterações.
- **Bloqueio de arquivos sensíveis (`404`):** acesso HTTP direto bloqueado para `dados_progresso.json`, `server.py`, scripts `.bat`/`.vbs`/`.py`/`.pyc`/`.tmp` e arquivos ocultos (`.*`).
- **Cache seguro:** o `sw.js` ignora explicitamente `/api/*` para nunca servir estado antigo, e arquivos `.html`, `.js` e `.webmanifest` respondem com `Cache-Control: no-cache`.

---

## 8. Rotina de Uso & Backup

- **Após cada sessão (~30s):** registre data, trilha, horas e nota curta em **Registro & KPIs**; marque tópicos apenas depois de praticar.
- **Semanal (~3 min):** atualize o *DoD* do projeto ativo em **Projetos (`P0–P4`)** e marque níveis conquistados com evidência em **Domínio (`25×4`)**.
- **Mensal (~2 min):** preencha horas reais em **Cronograma & Rotina**, revise os KPIs e clique em **↓ Exportar Backup (`.json`)**.

> **Dica contra formatação:** mantenha uma cópia periódica do backup `.json` (ou do `dados_progresso.json`) em nuvem pessoal (Google Drive / OneDrive). O `localStorage` é isolado por origem (`file:///` × `http://127.0.0.1:18765` × `https://...`), então use Exportar/Importar se trocar de endereço.

---

## Nota sobre dados pessoais antes de publicar

Antes de fazer `git push`, confira com `git status` que `dados_progresso.json`, `backup_*.json` e `__pycache__/` estão ignorados pelo `.gitignore`. Se alterar `iniciar_pwa_local.bat` no seu PC, revise antes de commitar para não publicar endereços privados da sua tailnet.
