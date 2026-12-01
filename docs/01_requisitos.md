# 01 Requisitos

Duas visões: o **admin** gera e publica, e a **dashboard** mostra a versão publicada. Os requisitos são identificados, descritos e verificáveis ([ISO/IEC/IEEE 29148](https://www.iso.org/standard/72089.html)), e os critérios de pronto estão em `06_backlog.md`.

## Admin (`/admin`)

| ID | Requisito | Descrição |
|---|---|---|
| RF-A01 | Acesso | Na primeira visita a `/admin`, sem usuário no banco, uma tela de configuração cria a conta (e-mail e senha). Depois disso: login com e-mail e senha; senha com hash Argon2id; sessão no servidor com cookie `HttpOnly`, `Secure` e `SameSite=Strict`, válida por 7 dias; 10 tentativas erradas bloqueiam por 15 minutos; troca de senha e de e-mail na página de configurações do admin. Sem sessão, `/admin/**` leva ao login e a API responde 401. Usa bibliotecas consolidadas, sem criptografia própria. Referências: [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) e [Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html). |
| RF-A02 | Programas | Dicionário fixo dos 5 PPGs da UFN (`config/programs.yaml`): coleção, sigla, nomes anteriores, descrição, data de criação e link do questionário. O admin escolhe quais programas processar e quais publicar. O endereço do OAI-PMH é configurável e testável. |
| RF-A03 | Coleta | [OAI-PMH 2.0](https://www.openarchives.org/OAI/openarchivesprotocol.html) (`xoai`), completa ou incremental (`from=`), retomável. O total é conferido com o `completeListSize` e com a página web. Mostra quantos registros são novos, alterados ou iguais. |
| RF-A04 | Limpeza e carga | Regras do Artigo 1, adaptadas: nomes, idioma, palavras-chave, datas, deduplicação, ano pela capa. Cada correção fica em auditoria. Registros cujo programa não bate com a coleção vão para revisão. |
| RF-A05 | Texto completo | Download dos PDFs conferido pelo MD5 que o TEDE informa no xoai (bundle `ORIGINAL`, campos `checksum` e `checksumAlgorithm`): arquivo que falta é baixado, arquivo com MD5 diferente é baixado de novo e sobrescrito, arquivo igual fica como está. A conferência roda sempre que a limpeza dos metadados é refeita. PDF para Markdown (Docling na GPU), com introdução, conclusão e corpo extraídos. Tradução por LLM só do que falta em inglês, marcada como tradução. Só reprocessa o que mudou. |
| RF-A06 | Modelagem | Modelo, entrada, K ou tamanho mínimo, sementes e vocabulário configuráveis, com o padrão definido na etapa 5. Usa a GPU quando há. Cada execução fica salva com parâmetros e versões. |
| RF-A07 | Rótulos e facetas | Rótulo PT e EN por LLM para cada tópico, editável. Facetas (nanossistema, aplicação, métodos) com o trecho do texto que serve de evidência. Cada tópico tem um código estável (T01…) dentro da versão. |
| RF-A08 | OpenAlex | [Classificador v2](https://github.com/ourresearch/openalex-topic-classification) na GPU, com a API como alternativa. Guarda até 3 tópicos por trabalho, com posição e probabilidade, mais a hierarquia Domain → Field → Subfield → Topic ([Topics](https://docs.openalex.org/api-entities/topics)). |
| RF-A09 | Literatura relacionada | Artigos do OpenAlex mais próximos de cada tópico e de cada trabalho, com o motivo da escolha (`03_metodo.md`). |
| RF-A10 | Comparação e tendência | Cruzamento tópico local × OpenAlex nos 4 níveis, séries anuais no mundo e no Brasil, tendência e análise de ausência (`notas/openalex_ausencia.md`). |
| RF-A11 | Métricas | Métricas de cada execução, globais e por tópico, com comparação entre execuções (`03_metodo.md`). |
| RF-A12 | Relatórios | Relatório por execução e por programa, exportável em HTML, CSV, SVG e PNG. |
| RF-A13 | Jobs | Cada etapa é um job, um de cada vez, com estado, log, progresso e cancelamento. Os jobs também rodam pela linha de comando. |
| RF-A14 | Revisão | Fusão de pesquisadores duplicados e conferência de nomes de programa. |
| RF-A15 | Publicação | Publicar, despublicar, voltar a uma versão anterior e congelar a versão durante a coleta. Exportar a versão para outra instância. |
| RF-A16 | Análise qualitativa | Importa o CSV no formato que o Google Forms exporta (piloto ou coleta) e calcula na hora as estatísticas e gráficos de `03_metodo.md`. O texto de resultados é escrito à mão ou rascunhado pelo LLM local. Só existe na instância local. |
| RF-A17 | ODS | Cada trabalho recebe os Objetivos de Desenvolvimento Sustentável com o [classificador aberto do OpenAlex](https://github.com/ourresearch/openalex-sdgs), rodado na máquina local: o mesmo texto do OpenAlex (título, resumo e local de publicação), vetor do [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) e a camada de 17 objetivos. Guarda o `score` de cada objetivo; o limiar de marcação parte de 0,4 e é fixado pela validação no domínio (V1 a V4 em `notas/ods.md`), feita depois dos tópicos. Agrega por tópico, por período e por programa, e cruza com os tópicos locais (`notas/ods.md`). |

## Dashboard (`/dashboard/{sigla}`)

| ID | Requisito | Descrição |
|---|---|---|
| RF-D01 | Rotas | Os 5 programas podem ser publicados; os que não passaram pela validação com a comunidade mostram o aviso "tópicos não validados pela comunidade". As siglas são `ppgnano`, `ppgecimat`, `ppgcsv`, `ppgsmi` e `ppgehl`. `/dashboard` lista os programas publicados e `/` redireciona para lá. Sigla desconhecida ou sem versão publicada dá 404. Subpáginas: `/dashboard/{sigla}/topicos/T03` e `/dashboard/{sigla}/trabalhos/{handle}`. |
| RF-D02 | Visão geral | Trabalhos, dissertações e teses, distribuição por ano, orientadores, coorientação e acesso aberto. |
| RF-D03 | Tópicos | Catálogo T01…Tn com rótulo, termos, tamanho, área e evolução. |
| RF-D04 | Tópico | Termos, trabalhos representativos, facetas, evolução, bloco "Local × Mundo" (hierarquia OpenAlex, tendência, aviso de cobertura) e literatura relacionada. |
| RF-D05 | Tópicos × trabalhos | Mapa 2D dos trabalhos por tópico e matriz ano × tópico. Tocar num ponto abre o trabalho. |
| RF-D06 | Busca | Por palavra em título, resumo, palavras-chave e nomes, sem diferenciar acentos, mostrando os tópicos onde o termo aparece. |
| RF-D07 | Trabalho | Metadados, autores e orientadores, banca (como texto), tópicos, ODS, tópicos do OpenAlex, trabalhos parecidos, literatura relacionada e link para o TEDE. Mostra o código do trabalho com um botão de copiar, para o bloco F do questionário. |
| RF-D08 | Método | Página curta: significado do nome ASTAS, ODS com que o próprio ASTAS contribui, origem dos dados, modelo, métricas em linguagem simples e limites. |
| RF-D09 | Questionário | Botão para o formulário, visível só quando o programa tem link. |
| RF-D10 | Idioma e tema | PT e EN, tema claro e escuro, desenho primeiro para o celular (`04_interface.md`). |
| RF-D11 | ODS | ODS como selos no trabalho, só os 17 que o modelo prevê, com o nome adaptado pelo [Ipea](https://www.ipea.gov.br/ods/) em português e o nome do [OpenAlex](https://api.openalex.org/sdgs) em inglês, e com os ícones oficiais usados como manda a [diretriz da ONU](https://www.un.org/sustainabledevelopment/wp-content/uploads/2023/09/E_SDG_Guidelines_Sep20238.pdf); distribuição dos ODS em cada tópico e no programa, com a evolução por período; aviso de que a marcação é automática, com os números da validação, e de que não há endosso da ONU. |

## Não funcionais

| ID | Requisito |
|---|---|
| RNF01 | `docker compose up -d` sobe banco, API, web e worker, com configuração no `.env`. |
| RNF02 | PostgreSQL com pgvector é o único banco. Arquivos (PDF, Markdown, figuras) ficam em `media/`. O esquema `work` é separado do esquema `pub` (versão publicada). |
| RNF03 | A dashboard só lê o esquema `pub`: p95 abaixo de 1 s com 160 acessos simultâneos, sem GPU. |
| RNF04 | Geração na GPU NVIDIA quando há. Sem GPU (por exemplo, na VPS), só os jobs que dependem de API, pelo OpenAlex e pelo Gemini, e só quando o admin quiser. |
| RNF05 | `media/`, `data/` e `cache/` ficam fora do git. Para a VPS vai só a exportação da versão publicada. |
| RNF06 | Componentes do [FUSE UI](https://fuseui.overclk.tech/llms.txt) como vêm da biblioteca. A animação usa o módulo [Animation](https://fuseui.overclk.tech/animation.md) e respeita [`prefers-reduced-motion`](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion). |
| RNF07 | Telas conferidas em 360, 768 e 1280 px, claro e escuro, PT e EN. Nada depende de passar o mouse. |
| RNF08 | A parte pública não tem login, cookies de rastreamento nem log de acesso. Senhas com argon2. As respostas do questionário não saem da instância local nem vão para APIs externas. |
| RNF09 | Segredos só no `.env`. O repositório traz apenas o `.env.example`. |
| RNF10 | Textos da interface só nos arquivos de tradução. |
| RNF11 | Cada execução e cada versão publicada registram sementes, versões, modelos, hashes das entradas e a máquina. |
| RNF12 | Log de cada ação relevante (ação, métrica, tempo). |
| RNF13 | Rodapé: "Desenvolvido por Luiz Batista Cardoso · design com FUSE UI, da Overclock". |
