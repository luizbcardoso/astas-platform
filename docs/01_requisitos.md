# 01 Requisitos

Versão 2, de 2026-11-29. Substitui a versão 1 do mesmo dia: o motivo está em `docs/03_decisoes.md`, D11. A forma segue a recomendação de requisitos identificados, descritos e verificáveis (ISO/IEC/IEEE 29148; PRESSMAN; MAXIM; SOMMERVILLE; ver `docs/referencias.md`).

A plataforma tem **duas visões**:

1. **Painel administrativo**, em `/admin`, com login. Gera tudo: coleta, limpeza, tópicos, OpenAlex, métricas, relatórios e publicação.
2. **Dashboard pública por programa**, sem login. Mostra só a versão publicada, e o PPGNano é o caso de uso.

**Fluxo completo:** o administrador roda o pipeline no painel, confere o relatório e publica. A URL pública fica pronta, o administrador cola o link do formulário e envia a URL aos participantes, que respondem no formulário.

Prioridade: **M** é obrigatório na versão final, **D** é desejável.

## Visão 1: Painel administrativo

| ID | Requisito | Descrição | P |
|---|---|---|---|
| RF-A01 | Acesso | Painel em `/admin`, protegido por login com usuário e senha e sessão em cookie `HttpOnly`. Existe um só administrador, criado na primeira subida com `ADMIN_EMAIL` e `ADMIN_PASSWORD` do `.env`. O `.env.example` traz uma senha de exemplo, e o sistema obriga a trocá-la no primeiro login. Não há cadastro público. Sem sessão válida, toda rota `/admin/**` leva ao login, e a API do admin responde 401. Proteção contra força bruta: limite de tentativas por IP e espera crescente. | M |
| RF-A02 | Fonte e programas | URL do OAI-PMH e `metadataPrefix` configuráveis, com teste de conexão (`Identify`). O dicionário fixo traz os 5 PPGs da UFN: coleção, sigla, nomes históricos, descrição, data de criação, site e link do questionário. O administrador marca quais programas são processados e quais são publicados. | M |
| RF-A03 | Extração otimizada | Coleta completa na primeira vez e incremental depois (`from=` com a data da última coleta). Cada página fica em cache para retomar uma coleta interrompida. O total é conferido com o `completeListSize` e com a contagem da página web. Mostra progresso, tempo e quantos registros são novos, alterados ou iguais. | M |
| RF-A04 | Limpeza e carga | Regras do Artigo 1: nomes, idioma dos resumos, palavras-chave, datas, deduplicação e ano tirado da capa. Cada correção fica registrada em auditoria. O banco recebe só os programas escolhidos, e o registro cujo nome de programa não bate com a coleção vai para revisão. | M |
| RF-A05 | Textos completos | Baixa os PDFs, converte para Markdown e extrai introdução, conclusão e corpo. Traduz por LLM só o inglês que falta. Tudo fica em cache, e só o que mudou é processado de novo. | M |
| RF-A06 | Modelagem configurável | O administrador escolhe o modelo, a entrada (resumo EN, resumo PT, texto completo ou vetores combinados), o K ou o tamanho mínimo, as sementes e as regras do vocabulário. O padrão é o modelo definitivo da etapa 5. Usa a GPU quando ela existe, e cada execução fica salva com parâmetros, versões e sementes. | M |
| RF-A07 | Rótulos e facetas | Um LLM escreve o rótulo de cada tópico a partir de até 15 títulos; o padrão é Ollama local, com Gemini como alternativa. Cada trabalho recebe facetas (nanossistema, aplicação e métodos), cada uma com a evidência citada do texto. O administrador pode editar os rótulos. Cada tópico ganha um código estável (T01, T02…). | M |
| RF-A08 | Classificação OpenAlex | Classificador v2 na GPU, em 8 bits, com a API como alternativa automática. Guarda os 3 tópicos principais com as probabilidades e a hierarquia Domain, Field, Subfield e Topic. Quando as duas rotas rodam, mostra a concordância entre elas. | M |
| RF-A09 | Literatura relacionada | Encontra, para cada tópico local e para cada trabalho, os artigos mais relacionados da literatura mundial e diz por que cada um foi escolhido. O algoritmo está em `docs/05_verificacao.md`. | M |
| RF-A10 | Comparação e tendências | Cruzamento nos quatro níveis da hierarquia, pegadas, AMI por nível, séries anuais no mundo e no Brasil e tendência de cada linha (sobe ou desce). Inclui a análise de ausência com teste de sensibilidade (`docs/notas/openalex_ausencia.md`). | M |
| RF-A11 | Verificação quantitativa | Métricas de cada execução, globais e por tópico (`docs/05_verificacao.md`). Compara execuções e aplica a regra de escolha v2 do Artigo 2. | M |
| RF-A12 | Relatórios | Uma página de relatório por execução e por programa, com todos os gráficos e tabelas. Exporta em HTML, CSV e figuras SVG/PNG, para a dissertação e o artigo. | M |
| RF-A13 | Etapas (jobs) | Cada etapa roda como um job, um de cada vez, com estado, log ao vivo, métricas e tempo, e pode ser cancelada. Os mesmos jobs rodam também pela linha de comando. | M |
| RF-A14 | Revisão | Unir pesquisadores(as) duplicados(as) e conferir as variações de nome dos programas. | M |
| RF-A16 | Análise qualitativa | Painel para importar as respostas do questionário (CSV exportado do formulário, sem dados pessoais) e gerar a análise: mediana e parte de 4 e 5 por item e por tópico, "nenhum representa", alfa de Krippendorff, Kruskal-Wallis por vínculo e por área, escore SUS e Spearman entre a nota humana e as métricas de cada tópico. Gera gráficos e um texto de resultados e conclusão, escrito à mão ou rascunhado por LLM **local** (Ollama) e sempre revisável. Separa piloto e coleta. Exporta relatório (HTML, CSV, SVG/PNG). | M |
| RF-A15 | Publicação | Gera a versão publicada de um programa, com manifesto de reprodutibilidade. Permite publicar e despublicar (sem versão publicada a página responde 404), voltar a uma versão anterior e exportar a versão para outra instância, a VPS. | M |

## Visão 2: Dashboard pública por programa

| ID | Requisito | Descrição | P |
|---|---|---|---|
| RF-D01 | Endereço | `/dashboard/{sigla}` mostra só a versão publicada. As siglas são fixas: `ppgnano`, `ppgecimat`, `ppgcsv`, `ppgsmi` e `ppgehl` (`config/programs.yaml`). Sigla desconhecida ou programa sem versão publicada respondem 404. `/dashboard` lista os programas publicados e `/` leva para lá. As subpáginas seguem `/dashboard/{sigla}/topicos/T03`, `/dashboard/{sigla}/trabalhos/{handle}` e assim por diante. | M |
| RF-D02 | Visão geral | Trabalhos publicados, dissertações e teses, distribuição por ano, orientadores, coorientação e acesso aberto. Os números ficam escritos, sem depender de passar o mouse. | M |
| RF-D03 | Catálogo de tópicos | T01 a Tn, cada um com rótulo, termos, número de trabalhos, área e evolução no tempo. O código aparece em todas as telas, porque é ele que liga a resposta do formulário ao tópico. | M |
| RF-D04 | Página do tópico | Termos, trabalhos representativos, facetas e evolução. Inclui o bloco "Local × Mundo" (Domain, Field, Subfield e Topic; tendência no mundo e no Brasil; aviso de cobertura) e a literatura mundial relacionada. | M |
| RF-D05 | Tópicos × trabalhos | Mapa 2D dos trabalhos, coloridos pelo tópico, e matriz ano × tópico. Tocar num ponto abre o trabalho. | M |
| RF-D06 | Busca | Por palavra em título, resumo, palavras-chave e nomes, sem diferenciar acentos. Mostra em quais tópicos o termo aparece, para o participante encontrar o próprio tema. | M |
| RF-D07 | Página do trabalho | Metadados, tópicos com peso, tópicos da OpenAlex, trabalhos parecidos do programa, literatura mundial relacionada e link para o TEDE. | M |
| RF-D09 | Como foi feito | Uma página curta com a origem dos dados, o modelo, as métricas principais em linguagem simples e os limites. | M |
| RF-D10 | Questionário | Botão "Avaliar o sistema", com o link colado no painel. O botão só aparece quando há link. | M |
| RF-D11 | Idioma e tema | PT e EN em três camadas: textos da interface em arquivos, conteúdo do acervo (original ou tradução por IA feita na geração e marcada) e conteúdo gerado nos dois idiomas. Troca por `?lang=` e por botão. Tema claro e escuro, seguindo o aparelho. Desenho primeiro para o celular. Detalhes em `docs/07_interface.md`. | M |

## Não funcionais

| ID | Requisito |
|---|---|
| RNF01 | **Docker primeiro.** `docker compose up -d` sobe banco, API, web e worker. Portas e segredos ficam no `.env`. |
| RNF02 | **PostgreSQL é o único banco**, sem DuckDB. Usa a imagem com a extensão pgvector e migrações versionadas. Dados, métricas, embeddings (pgvector), cache de API e de LLM e a fila de jobs ficam nele. Em `media/` ficam só os arquivos binários e de texto (PDF, Markdown extraído, figuras). As tabelas de trabalho ficam separadas das tabelas da versão publicada. |
| RNF03 | **Dashboard leve.** Não usa GPU nem modelo: só lê a versão publicada. Meta: p95 abaixo de 1 s com 160 acessos simultâneos. |
| RNF04 | **Geração.** GPU NVIDIA preferida (testado numa RTX A4000 com 16 GB), com API do OpenAlex e Gemini como alternativa automática quando não há GPU. |
| RNF05 | **Dados fora do git.** `data/` e `cache/` não são versionados: quem clona gera os próprios dados. Para a VPS vai só a versão publicada exportada. |
| RNF06 | **FUSE UI.** Os componentes e tokens são usados como vêm da biblioteca. O que ela não oferece fica sem gambiarra, e a falta é registrada em `docs/03_decisoes.md`. A animação respeita `prefers-reduced-motion`. |
| RNF07 | **Celular e computador.** Telas conferidas em 360, 768 e 1280 px, claro e escuro, PT e EN. Nada depende de passar o mouse. |
| RNF08 | **Privacidade.** A parte pública não tem login, cookies nem log de acesso. O painel usa cookie de sessão `HttpOnly`, `Secure` e `SameSite=Strict`, e a senha é guardada com argon2. As respostas do questionário entram só na instância local do administrador (RF-A16): nunca na versão publicada, nunca exportadas para a VPS, nunca enviadas a API externa (o rascunho por IA usa só o LLM local). Ao fim da coleta ficam guardadas como o CEP define. |
| RNF09 | **Segredos** só no `.env`. O repositório traz apenas `.env.example`. |
| RNF10 | **Textos da interface** só nos arquivos de tradução, curtos e diretos. |
| RNF11 | **Reprodutibilidade.** Cada execução e cada versão publicada registram sementes, versões, modelos, hashes das entradas e a máquina. |
| RNF12 | **Log** de cada ação relevante, com ação, métrica e tempo. |
| RNF13 | **Documentação.** Um arquivo por etapa em `docs/`, diagramas em Mermaid e experimentos (bons e ruins) em `docs/experimentos/`. Toda escolha cita a fonte em `docs/referencias.md`. |
| RNF14 | **Créditos.** Rodapé com "Desenvolvido por Luiz Batista Cardoso · design com FUSE UI, da Overclock". |
