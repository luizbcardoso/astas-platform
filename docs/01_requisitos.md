# 01 Requisitos

Data: 2026-11-29. Cada requisito tem um identificador fixo, usado no plano (`docs/02_etapas.md`), nos commits e nos testes. A prioridade é **M** (obrigatório na versão final) ou **D** (desejável).

## Funcionais: dashboard pública

| ID | Requisito | P |
|---|---|---|
| RF01 | A dashboard de cada programa fica em `/{sigla}` (ex.: `/ppgnano`). Sigla desconhecida ou programa não publicado responde 404. A raiz `/` lista os programas publicados. | M |
| RF02 | **Visão geral:** trabalhos publicados, dissertações e teses, primeiro e último ano, distribuição por ano, número de orientadores, parte com resumo em inglês e parte em acesso aberto. | M |
| RF03 | **Tópicos:** lista dos tópicos do programa com número, rótulo, termos principais, número de trabalhos e evolução no tempo. | M |
| RF04 | **Página do tópico:** termos, subtópicos, trabalhos mais representativos, evolução local por ano e correspondência com os tópicos do OpenAlex (topic, subfield, field). | M |
| RF05 | **Tópicos × trabalhos:** uma visualização da relação entre tópicos e trabalhos ao longo do tempo (ex.: matriz ano × tópico ou mapa 2D dos trabalhos coloridos por tópico). | M |
| RF06 | **Local × global:** para cada tópico, a produção do programa ao lado da produção mundial no OpenAlex por ano, com o aviso de que o OpenAlex não cobre toda a literatura (`docs/notas/openalex_ausencia.md`). | M |
| RF07 | **Busca:** uma palavra ou frase procurada em títulos, resumos, palavras-chave e nomes, mostrando em quais tópicos e trabalhos aparece, sem diferenciar acentos. | M |
| RF08 | **Página do trabalho:** título, autor(a), orientação, ano, tipo, resumo, palavras-chave, tópicos com peso, tópicos do OpenAlex, trabalhos parecidos e link para o TEDE. | M |
| RF09 | **Página do(a) pesquisador(a):** nome, descrição (vazia até ser preenchida no painel), papéis, trabalhos, tópicos relacionados e programas. | M |
| RF10 | Interface em português e inglês, com o idioma original de cada texto indicado e as traduções por IA marcadas. | M |
| RF11 | Tema claro e escuro, seguindo o aparelho, com botão para trocar. | M |
| RF12 | Botão "Responder questionário" com link configurável por programa (aparece só se houver link). | M |
| RF13 | Página Sobre curta: o que é o ASTAS, de onde vêm os dados e créditos. | M |

## Funcionais: painel administrativo

| ID | Requisito | P |
|---|---|---|
| RF20 | O painel fica num caminho definido no `.env` (`ADMIN_PATH`), sem link em nenhuma página pública. Qualquer outro caminho de administração responde 404. | M |
| RF21 | Login com usuário e senha. O primeiro administrador é criado por comando na instalação; não há cadastro público. | M |
| RF22 | **Fonte do TEDE:** configurar a URL do OAI-PMH e o `metadataPrefix`, e testar a conexão (verbo `Identify`). | M |
| RF23 | **Programas:** ver os cinco programas do dicionário, editar sigla, nomes, descrição, data de criação, site e link do questionário, e escolher quais são processados e publicados. | M |
| RF24 | **Processamento:** disparar as etapas (coleta, limpeza, carga, tópicos, OpenAlex, LLM, publicação), uma de cada vez, e ver estado, tempo, métricas e log de cada execução. | M |
| RF25 | **Revisão:** unir pesquisadores(as) duplicados(as), preencher descrições, revisar rótulos de tópicos e conferir as variações de nome dos programas. | M |
| RF26 | **Publicação:** gerar uma versão publicada (snapshot) por programa, ver as anteriores e voltar a uma delas. A dashboard só lê a versão publicada. | M |
| RF27 | **IA:** escolher o provedor de LLM (Ollama local ou Gemini) e a rota do classificador do OpenAlex (GPU local ou API), e testar se estão disponíveis. | M |

## Funcionais: processamento

| ID | Requisito | P |
|---|---|---|
| RF30 | Coleta OAI-PMH completa ou incremental, com conferência do total contra a página web do TEDE (regras do `astas-minimal`). | M |
| RF31 | Limpeza, normalização de nomes e deduplicação (regras do `astas-minimal`). | M |
| RF32 | Cada trabalho pertence ao programa da sua coleção do TEDE. Os nomes históricos do programa (`dc.publisher.program`) são unificados pelo dicionário, e os registros cujo nome não bate com a coleção vão para revisão. | M |
| RF33 | Coletor das descrições e datas de criação dos programas a partir das páginas da UFN e do TEDE, guardando a fonte e a data da coleta para revisão. | M |
| RF34 | Modelagem de tópicos por programa. O NMF com K=10 sobre os resumos em inglês é a referência do PPGNano e deve reproduzir o Artigo 2. Os outros programas usam o mesmo procedimento de escolha de K. | M |
| RF35 | Estudo de métodos novos ao lado do NMF (ex.: BERTopic com bge-m3, rótulos e hierarquia por LLM, alinhamento com os subtopics do OpenAlex), comparados com as mesmas métricas. Um método só substitui a referência com o motivo registrado. | M |
| RF36 | Rótulo de cada tópico gerado por LLM a partir dos termos e dos trabalhos representativos, com a evidência guardada e revisão no painel. | M |
| RF37 | Classificação de cada trabalho nos tópicos do OpenAlex pelo classificador local na GPU, com a API como alternativa automática. | M |
| RF38 | Contagens mundiais por ano no OpenAlex para cada tópico do OpenAlex ligado a um tópico local, com o registro dos períodos sem trabalhos relevantes. | M |
| RF39 | Tradução por IA dos títulos e palavras-chave em inglês que faltam, com cache versionado. | M |
| RF40 | Trabalhos parecidos por similaridade de embeddings. | M |
| RF41 | Facetas por LLM (nanossistema, aplicação, método), como no notebook 09 do `astas-topicmodel`. | D |

## Não funcionais

| ID | Requisito |
|---|---|
| RNF01 | **Docker primeiro.** `docker compose up -d` sobe banco, API, frontend e worker. As portas e os segredos ficam no `.env`. |
| RNF02 | **Banco PostgreSQL** (container oficial), com migrações versionadas. |
| RNF03 | **Dashboard leve:** ela não usa GPU nem modelo; só lê a versão publicada. Meta: p95 abaixo de 1 s com 160 acessos simultâneos (mesma meta do `astas-interface`). |
| RNF04 | **Processamento:** exige GPU NVIDIA ou APIs externas. A GPU é preferida, porque o volume de chamadas às APIs é grande. Sem GPU, o classificador usa a API do OpenAlex e o LLM usa o Gemini. Testado numa RTX A4000 com 16 GB. |
| RNF05 | **Design FUSE UI:** os componentes e tokens do FUSE UI são usados como vêm da biblioteca, sem sobrescrever o estilo deles. O CSS próprio cobre só o layout. |
| RNF06 | **Celular e computador:** cada tela é conferida em 360, 768 e 1280 px, nos temas claro e escuro, em PT e EN, comparando as capturas. Nada depende de passar o mouse. |
| RNF07 | **Privacidade:** a parte pública não usa login, cookies nem log de acesso. O painel usa cookie de sessão `HttpOnly`, `Secure` e `SameSite=Strict`, e a senha é guardada com argon2. |
| RNF08 | **Segredos** (chaves do OpenAlex e do Gemini, senha do banco) só no `.env`, que fica fora do git. O repositório traz apenas o `.env.example`. |
| RNF09 | **Textos:** nenhum texto da interface fica fixo no código; todos vêm dos arquivos de tradução. Textos curtos e diretos. |
| RNF10 | **Reprodutibilidade:** cada versão publicada registra sementes, versões das bibliotecas e modelos, hashes das entradas e a máquina usada. |
| RNF11 | **Log** de cada ação relevante com ação, métrica e tempo. |
| RNF12 | **Código simples:** Python 3.12 e TypeScript, sem comentários óbvios, testes nas regras do processamento e CI no GitHub (lint, testes e build). |
| RNF13 | **Documentação:** README com tutorial de instalação, um arquivo por etapa em `docs/` e diagramas em Mermaid. |
| RNF14 | **Créditos:** o rodapé diz "Desenvolvido por Luiz Batista Cardoso · design com FUSE UI, da Overclock". |
