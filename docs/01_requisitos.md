# 01 Requisitos

Duas visões: o **admin** gera e publica, e a **dashboard** mostra a versão publicada. Os requisitos são identificados, descritos e verificáveis ([ISO/IEC/IEEE 29148](https://www.iso.org/standard/72089.html)), e os critérios de pronto estão em `06_backlog.md`.

## Admin (`/admin`)

| ID | Requisito | Descrição |
|---|---|---|
| RF-A01 | Acesso | Na primeira visita a `/admin`, sem usuário no banco, uma tela de configuração cria a conta (e-mail e senha), mediante um código de uso único (`ADMIN_SETUP_TOKEN`), para ninguém tomar a conta antes. Se o `.env` não tiver o código, a API gera um ao iniciar e o mostra no log; o código deixa de valer quando a conta é criada. Senha com pelo menos 12 caracteres ([NIST SP 800-63B](https://pages.nist.gov/800-63-4/sp800-63b.html)). O token de sessão é novo a cada login, e as rotas do admin que mudam dados conferem o cabeçalho `Origin`. Depois disso: login com e-mail e senha; senha com hash Argon2id; sessão no servidor com cookie `HttpOnly`, `Secure` e `SameSite=Strict`, válida por 7 dias; 10 tentativas erradas bloqueiam por 15 minutos; troca de senha e de e-mail na página de configurações do admin. Sem sessão, `/admin/**` leva ao login e a API responde 401. Usa bibliotecas consolidadas, sem criptografia própria. Referências: [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) e [Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html). |
| RF-A02 | Programas | Dicionário fixo dos 5 PPGs da UFN (`config/programs.yaml`): coleção, sigla, nomes anteriores, descrição, data de criação e logo. No admin: quais programas processar e quais publicar, e o link do questionário (só no banco). O endereço do OAI-PMH vem do `.env`, com teste de conexão (`Identify`) no admin. |
| RF-A03 | Coleta | [OAI-PMH 2.0](https://www.openarchives.org/OAI/openarchivesprotocol.html) (`xoai`), completa ou incremental (`from=`), retomável. O total é conferido com o `completeListSize` e com a página web. Mostra quantos registros são novos, alterados, iguais ou apagados (`<header status="deleted">`); um registro apagado sai da próxima versão publicada. |
| RF-A04 | Limpeza e carga | Regras do Artigo 1, adaptadas: nomes, idioma, palavras-chave, datas, deduplicação, ano pela capa. Cada correção fica em auditoria. Registros cujo programa não bate com a coleção vão para revisão. |
| RF-A05 | Texto completo | Download dos PDFs conferido pelo MD5 que o TEDE informa no xoai (bundle `ORIGINAL`, campos `checksum` e `checksumAlgorithm`): arquivo que falta é baixado, arquivo com MD5 diferente é baixado de novo e sobrescrito, arquivo igual fica como está. A conferência roda sempre que a limpeza dos metadados é refeita. Escolha da versão final antes de extrair (D71) e extração em camadas, com seções pelo sumário (D70, `guias/extracao_pdf/`). Resumo em inglês: o dos metadados, senão o do PDF, senão uma tradução por LLM do original, marcada como IA, feita depois da calibração (E5-04a; `03_metodo.md`). Só reprocessa o que mudou. |
| RF-A06 | Modelagem | Modelo, entrada, K ou tamanho mínimo, sementes e vocabulário configuráveis, com o padrão definido na etapa 5. Usa a GPU quando há. Cada execução fica salva com parâmetros e versões. |
| RF-A07 | Rótulos e facetas | Rótulo PT e EN por LLM para cada tópico, editável. Facetas (nanossistema, aplicação, métodos) com o trecho do texto que serve de evidência. Cada tópico tem um código estável dentro da versão, em ordem de tamanho (T01 é o maior). |
| RF-A08 | OpenAlex | [Classificador v2](https://github.com/ourresearch/openalex-topic-classification) na GPU, com a API como alternativa. Guarda até 3 tópicos por trabalho, com posição e probabilidade, mais a hierarquia Domain → Field → Subfield → Topic ([Topics](https://docs.openalex.org/api-entities/topics)). |
| RF-A09 | Literatura relacionada | Artigos do OpenAlex mais próximos de cada tópico e de cada trabalho, com o motivo da escolha (`03_metodo.md`). |
| RF-A18 | Parecidos e mapa | Para cada execução: os 5 trabalhos mais parecidos de cada trabalho, pelo embedding escolhido (`related_work`), e a projeção 2D dos trabalhos, com método e semente registrados (`paper_projection`); o método da projeção é escolhido na etapa 5, com UMAP e semente fixa como ponto de partida. |
| RF-A10 | Comparação e tendência | Cruzamento tópico local × OpenAlex nos 4 níveis, séries anuais no mundo e no Brasil, tendência e análise de ausência (`notas/openalex_ausencia.md`). |
| RF-A11 | Métricas | Métricas de cada execução, globais e por tópico, com comparação entre execuções (`03_metodo.md`). |
| RF-A12 | Relatórios | Relatório por execução e por programa: página no admin com tabelas exportáveis em CSV e impressão em PDF pelo navegador, como no RF-A16. |
| RF-A13 | Jobs | Cada etapa é um job na fila do PostgreSQL. Roda um job por vez no total (D57), pego com `SELECT … FOR UPDATE SKIP LOCKED`, com estado, log, progresso, sinal de vida (job parado volta para a fila) e cancelamento conferido entre itens. A linha de comando põe o job na mesma fila. |
| RF-A14 | Revisão | Fusão de pesquisadores duplicados e conferência de nomes de programa. |
| RF-A15 | Publicação | Publicar, despublicar, voltar a uma versão anterior e congelar a versão durante a coleta. Congelada, a versão do programa não pode ser despublicada, trocada nem ter os rótulos editados; só o admin descongela, com registro (`02_arquitetura.md`). |
| RF-A16 | Análise qualitativa | Página do admin que lê o CSV exportado pelo Google Forms, em memória e sem guardar, pelo livro de códigos `config/questionario.yaml`, e mostra gráficos e um relatório simples (resumo, barras divergentes por afirmação, tabelas por tópico e por perfil, comentários), exportável como PDF pela impressão do navegador. Detalhe em `questionario.md`. |
| RF-A17 | ODS | Cada trabalho recebe os Objetivos de Desenvolvimento Sustentável com o [classificador aberto do OpenAlex](https://github.com/ourresearch/openalex-sdgs), rodado na máquina local junto com a classificação do OpenAlex. Entrada: título e resumo em inglês. Usa o vetor do [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) e a camada de 17 objetivos. Guarda a média dos scores de 3 execuções. As análises usam o corte de 0,4 do OpenAlex; a dashboard mostra só a partir de 0,5 (D75). Agrega por tópico e por programa, sem comparar com trabalhos de fora do programa. Validado com os testes de consistência, disponibilidade, diversidade e concordância (`notas/ods.md`). |

## Dashboard (`/dashboard/{sigla}`)

| ID | Requisito | Descrição |
|---|---|---|
| RF-D01 | Rotas | Os 5 programas podem ser publicados; os que não passaram pela validação com a comunidade mostram o aviso "tópicos não validados pela comunidade". As siglas são `ppgnano`, `ppgecimat`, `ppgcsv`, `ppgsmi` e `ppgehl`. `/dashboard` lista os programas publicados e `/` redireciona para lá. Sigla desconhecida ou sem versão publicada dá 404. Subpáginas: `/dashboard/{sigla}/topicos/T03`, `/dashboard/{sigla}/trabalhos/{id}` (o número final do handle, por exemplo `1000` de `UFN-BDTD/1000`), `/dashboard/{sigla}/mundo` e `/dashboard/{sigla}/metodo`. Rota inexistente mostra a página de erro do FUSE; a API responde 404 para sigla, tópico ou trabalho que não existem em `pub`. O aviso de "não validado" não aparece no PPGNano. |
| RF-D02 | Visão geral | Trabalhos, dissertações e teses, distribuição por ano, orientadores, coorientação e acesso aberto. |
| RF-D03 | Tópicos | Catálogo T01…Tn com rótulo, termos, tamanho, área e evolução. A área de um tópico é o Domain do OpenAlex mais frequente (rank 1) entre os seus trabalhos; empate dá "multidisciplinar". |
| RF-D04 | Tópico | Termos, trabalhos representativos, facetas, evolução, bloco "Local × Mundo" (hierarquia OpenAlex, tendência, aviso de cobertura) e literatura relacionada. |
| RF-D05 | Tópicos × trabalhos | Mapa 2D dos trabalhos, colorido por área, e matriz período × tópico. Escolher um tópico destaca os pontos dele e lista os trabalhos abaixo do mapa; no celular, o mapa é ilustração e a lista é o caminho. |
| RF-D06 | Busca | No topo de Início, Tópicos e Trabalhos. Por palavra ou frase em título, resumo e palavras-chave (PT e EN) e nomes, sem diferenciar acentos ([`unaccent`](https://www.postgresql.org/docs/current/unaccent.html)), ignorando palavras vazias e mostrando resultados parciais. Acima dos trabalhos, o resumo "Tópicos onde o termo aparece", com a contagem e o link para cada tópico. |
| RF-D07 | Trabalho | Metadados, autores e orientadores, banca (como texto), tópicos, ODS, tópicos do OpenAlex, trabalhos parecidos, literatura relacionada e link para o TEDE. |
| RF-D08 | Método | Página curta: significado do nome ASTAS, ODS com que o próprio ASTAS contribui, origem dos dados, modelo, métricas em linguagem simples e limites. |
| RF-D09 | Questionário | Convite "Avaliar os tópicos" para o formulário, visível só quando o programa tem link (`04_interface.md`). |
| RF-D10 | Idioma e tema | PT e EN, tema claro e escuro, desenho primeiro para o celular (`04_interface.md`). |
| RF-D11 | ODS | Etiquetas pequenas e coloridas no trabalho, só com os 17 que o modelo prevê: em português, o nome adaptado pelo [Ipea](https://www.ipea.gov.br/ods/); em inglês, o nome do [OpenAlex](https://api.openalex.org/sdgs). Sem ícones. Mostra só os objetivos com score a partir de 0,5 (D75). Distribuição dos ODS em cada tópico e no programa, filtro por ODS na busca e, logo abaixo das etiquetas, o aviso de que a marcação é automática. |

## Não funcionais

| ID | Requisito |
|---|---|
| RNF01 | `docker compose --profile gpu up -d` (ou `COMPOSE_PROFILES=gpu` no `.env`) sobe banco, API, web e worker; sem GPU, `--profile cpu`. Configuração no `.env`. |
| RNF02 | PostgreSQL com pgvector é o único banco. Arquivos (PDFs e figuras) ficam em `media/`; as seções extraídas ficam no banco (`paper_section`). O esquema `work` é separado do esquema `pub` (versão publicada). |
| RNF03 | A dashboard só lê o esquema `pub`: p95 abaixo de 1 s com 160 acessos simultâneos, sem GPU, medido com o [k6](https://grafana.com/docs/k6/latest/) na máquina local. |
| RNF04 | Geração na GPU NVIDIA quando há. Sem GPU, os jobs que têm alternativa por API (OpenAlex e Gemini) usam a API, só quando o admin quiser. |
| RNF05 | `media/`, `data/` e `cache/` ficam fora do git. |
| RNF06 | Componentes do [FUSE UI](https://fuseui.overclk.tech/llms.txt) como vêm da biblioteca. A animação usa o módulo [Animation](https://fuseui.overclk.tech/animation.md) e respeita [`prefers-reduced-motion`](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion). |
| RNF07 | Telas conferidas em 360, 768 e 1280 px, claro e escuro, PT e EN. Nada depende de passar o mouse. Acessibilidade [WCAG 2.2](https://www.w3.org/TR/WCAG22/) AA: contraste, foco visível, `lang` correto, todo controle tocável com pelo menos 44 × 44 px no celular. |
| RNF08 | A parte pública não tem login, cookies de rastreamento nem log de acesso. Senhas com argon2. O CSV do questionário é lido em memória no admin, não é guardado e não vai para APIs externas nem LLMs. |
| RNF09 | Segredos só no `.env`. O repositório traz apenas o `.env.example`. |
| RNF10 | Textos da interface só nos arquivos de tradução. |
| RNF11 | Cada execução e cada versão publicada registram sementes, versões, modelos, hashes das entradas e a máquina. |
| RNF12 | Log de cada ação relevante do admin e dos jobs (ação, métrica, tempo), em JSON por linha. |
| RNF13 | Rodapé: "Desenvolvido por Luiz Batista Cardoso · design com FUSE UI, da Overclock". |
