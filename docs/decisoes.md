# Decisões

Cada decisão registra o que foi escolhido, o que havia antes e o motivo. Uma decisão substituída fica marcada, e a linha nova aponta para ela.

| # | Data | Decisão | Antes | Motivo |
|---|---|---|---|---|
| D01 | 2026-11-29 | Projeto novo que reúne coleta, tópicos e interface | Três repositórios separados | Uma plataforma que gera dashboards para vários programas. Os repositórios antigos ficam como registro dos artigos |
| D02 | 2026-11-29 | Vue 3 com FUSE UI na web e FastAPI na API | Dash imitando o visual do FUSE | O FUSE é feito para Vue. O backend em Python reaproveita os pipelines |
| D03 | 2026-11-29 | PostgreSQL | DuckDB | Login, fila de jobs e versões precisam de escrita concorrente |
| D04 | 2026-11-29 | ~~Admin em caminho secreto~~ (substituída por D23) | Sem login | |
| D05 | 2026-11-29 | O NMF K=10 do Artigo 2 é a linha de base e é reproduzido | Modelo congelado sem novos estudos | Comparabilidade com o artigo publicado |
| D06 | 2026-11-29 | LLM local Qwen3 14B, com Gemini Flash como alternativa | Qwen3 14B só para tradução | Um 27B em Q4 (cerca de 17 GB) não cabe nos 16 GB da A4000 |
| D07 | 2026-11-29 | Classificador do OpenAlex na GPU, com a API como alternativa | As duas rotas no Artigo 2 | Volume de chamadas e custo |
| D08 | 2026-11-29 | A plataforma substitui o `astas-interface` em astas.overclk.tech quando estiver pronta | `astas-interface` no ar | Uma só interface para o questionário |
| D09 | 2026-11-29 | Dicionário fixo dos 5 programas da UFN | Programa como parâmetro livre | São só 5 coleções, que mudam pouco |
| D10 | 2026-11-29 | A coleção do TEDE define o programa; os nomes anteriores servem só para exibição | Nome como está no registro | O mesmo programa mudou de nome ao longo do tempo |
| D11 | 2026-11-29 | Duas visões: admin e dashboard | Requisitos por camada | Separa quem gera de quem consulta |
| D12 | 2026-11-29 | O OpenAlex não entra na geração nem na escolha do modelo, só na comparação | Corpus de referência do OpenAlex na coerência do Artigo 2 | Se entrasse, os dois concordariam por construção. A coerência externa continua como um critério entre vários |
| D13 | 2026-11-29 | O modelo padrão é escolhido aqui, partindo dos candidatos do Artigo 2 | Só o NMF K=10 | O Artigo 2 deixou melhorias como trabalho futuro |
| D14 | 2026-11-29 | Questionário com área de formação (edital) e catálogo T01…Tn com "nenhum representa" | Lista de linhas oficiais | A lista de linhas oficiais não existe. O código do tópico liga a resposta ao sistema sem identificar ninguém |
| D15 | 2026-11-29 | Dados gerados fora do git; a VPS recebe só a versão publicada | Banco montado dentro do repositório da interface | Quem clona gera os seus dados; a VPS não recalcula nada |
| D16 | 2026-11-29 | Só componentes do FUSE UI; o que faltar fica de fora e é registrado | Visual imitado | Sem gambiarra. Exemplo: não há grafo, então a rede de pessoas sai |
| D17 | 2026-11-29 | Painel qualitativo no admin, só na instância local, com rascunho por LLM local | Notebook separado | Análise no próprio sistema, sem os dados saírem da máquina |
| D18 | 2026-11-29 | Piloto feito pela equipe da pesquisa antes do parecer | Piloto com pessoas de fora | Testar sem coletar dados de participantes |
| D19 | 2026-11-29 | O código dos repositórios anteriores é adaptado e melhorado, não copiado | Porte | Versão final; cada melhoria é registrada |
| D20 | 2026-11-29 | O extrator de PDF é escolhido por teste nos PDFs do acervo | pymupdf4llm sem comparação | Os benchmarks públicos divergem e alguns são do próprio fabricante |
| D21 | 2026-11-30 | Idiomas em três camadas, com traduções por IA marcadas e feitas na geração; troca por `?lang=` | Sem detalhe | Separa o texto do autor do texto da IA |
| D22 | 2026-11-30 | Celular primeiro: Navbar e Sheet no celular, App Shell e Sidebar no computador | Barra inferior própria | O FUSE não tem barra inferior |
| D23 | 2026-11-30 | Admin em `/admin`, dashboard em `/dashboard/{sigla}`, siglas fixas | D04 | O caminho secreto não protege mais que o login e confundia |
| D24 | 2026-11-30 | Domínio: `User` só para o admin; `Researcher` separado; papel na `Authorship`; até 3 tópicos do OpenAlex por trabalho; tópicos presos a uma execução; hierarquia do OpenAlex numa tabela só (`level`, `parent_id`) | Domínio com tabelas por nível e campos literais | Menos tabelas, nomes usuais e o mesmo poder de consulta |
| D25 | 2026-11-30 | ~~Artefatos em arquivos Parquet e npy~~ (substituída por D27) | | |
| D26 | 2026-11-30 | Sem página de pesquisador; os nomes aparecem no trabalho, com link para o TEDE | Página por pessoa | Simplicidade e foco em tópicos |
| D27 | 2026-11-30 | PostgreSQL como único banco (pgvector para embeddings, tabela de cache); `media/` para arquivos; CSV só para exportar | D25 | Um só lugar para os dados |
| D28 | 2026-11-30 | A banca é só texto no trabalho | Banca como pessoa no Artigo 1 | Não participa da construção do trabalho nem da autoavaliação |
| D29 | 2026-11-30 | Palavras-chave como listas, sem agrupamento | Tabela própria | Os tópicos já cumprem esse papel |
| D30 | 2026-11-30 | ~~Administrador criado pelo `.env`~~ (substituída por D39) | | |
| D31 | 2026-11-30 | Fases: exploração → piloto → congelamento → coleta → análise | Coleta com data fixa | O parecer do CEP ainda não saiu |
| D32 | 2026-11-30 | Documentação reduzida a contexto: requisitos, arquitetura, método, interface, ambiente, backlog, decisões e referências | Doze arquivos com sobreposição, plano antigo e roteiro de conversas | Menos repetição e nenhuma contradição entre arquivos |
| D33 | 2026-11-30 | Licença MIT para código e documentação | A definir | Permissiva, a mesma do FUSE UI. Os dados do TEDE não vão no repositório |
| D34 | 2026-11-30 | Os 5 programas passam pelo pipeline e ganham dashboard; os 4 sem validação levam o aviso "tópicos não validados pela comunidade". Só o PPGNano tem verificação completa e questionário | Escopo dos outros programas indefinido | Mostra que o sistema generaliza, sem afirmar validade onde ela não foi medida |
| D35 | 2026-11-30 | Períodos da tendência: no PPGNano, os do Artigo 2 (2008–2014, 2015–2020, 2021–2026); nos outros programas, três períodos de mesma duração a partir do primeiro ano | Indefinido | Comparabilidade com o Artigo 2 |
| D36 | 2026-11-30 | Três entradas para a modelagem: A (metadados EN), B (texto completo PT) e C (perfil por aspectos gerado por LLM, com evidência literal por campo) | Uma entrada principal e variantes | Testa a hipótese do texto mediado por LLM contra duas linhas de base. A literatura indica que o resumo genérico não ajuda e que a reescrita orientada a aspecto sim |
| D37 | 2026-11-30 | Chamadas diretas ao Ollama com saída JSON validada e pgvector como base vetorial, sem LangChain e sem ChromaDB | LangChain com ChromaDB considerado | Menos camadas e o pgvector já está no projeto. O perfil de cada trabalho cabe no contexto, então não precisa de RAG |
| D38 | 2026-11-30 | A coleta cobre o TEDE inteiro, de forma incremental. Limpeza e dashboards dos outros 4 programas ficam disponíveis, mas fora do escopo da dissertação (complementa D34) | Escopo indefinido | O estudo de caso é o PPGNano; o resto aproveita o mesmo código |
| D39 | 2026-11-30 | Conta do admin criada na tela de configuração da primeira visita; Argon2id; sessão no servidor de 7 dias; bloqueio de 15 min depois de 10 erros; troca de senha nas configurações | D30 | Padrão de mercado; senha no `.env` não faz sentido com banco. É uma proteção simples, feita com bibliotecas consolidadas |
| D40 | 2026-11-30 | `uv` com lockfile para o Python | pip com requirements | Reprodutibilidade exata das versões; a ferramenta nova vale o ganho |
| D41 | 2026-11-30 | O modelo é escolhido só por critérios internos; OpenAlex, tendência e questionário são validação externa | Proposta de escolher pela concordância com o OpenAlex | Evita a circularidade: o que escolhe o modelo não pode depois ser a prova de que ele é bom |
| D42 | 2026-11-30 | Todo embedding gerado, por qualquer método, fica no pgvector | Embeddings só dos modelos principais | Um único lugar; reaproveitamento entre métodos |
| D43 | 2026-11-30 | LLM local como principal, com API externa (compatível com OpenAI, ex.: GLM, ou Gemini) como alternativa, decidida por uma calibração em 20 trabalhos com critérios fixados antes | Local ou API escolhido por preferência | Mantém a abordagem local, que é mais barata, reproduzível e privada, mas só se ela se provar confiável. O critério está definido antes de rodar |
| D44 | 2026-11-30 | O LLM recebe metadados e seções extraídas, nunca o PDF inteiro; seções longas são resumidas uma a uma; `num_ctx` de 16.384 tokens, sem YaRN | Indefinido | Introdução e conclusão (mediana de 1.482 palavras) e os resumos cabem com folga. O cache do Qwen3-14B ocupa cerca de 0,16 MB por token, então 16K somam cerca de 2,7 GB aos 9,3 GB do modelo e cabem nos 16 GB. A Qwen não recomenda YaRN abaixo de 32K |
| D45 | 2026-11-30 | Rede do trabalho com uma biblioteca de grafo dedicada (candidata: Cytoscape.js), só nesse bloco e com as cores do tema do FUSE | Sem grafo (D16) | O FUSE não oferece grafo. Uma biblioteca para o que falta não imita componente nenhum |
| D46 | 2026-11-30 | Barra inferior no celular com as 4 seções, montada com Button do FUSE | D22 (Navbar e Sheet) | Funcionou bem no `astas-interface`. Compor componentes existentes é uso normal da biblioteca |
| D47 | 2026-11-30 | Protótipo navegável na etapa 2, com os dados do Artigo 2 exportados uma vez para JSON (`data/fixtures/`, fora do git), lidos em modo somente leitura do `astas-interface` | Interface só na etapa 10 | Valida a navegação e o desenho cedo, antes do pipeline. A leitura do banco antigo fica num script de uso único, fora do código da aplicação |
| D48 | 2026-11-30 | Logos em duas versões por tema (`-on-light` e `-on-dark`). Os originais ficam como recebidos e as versões derivadas só trocam a cor | Um arquivo por logo | O logo do PPGNano é todo branco e o da UFN é azul-escuro: cada um some num dos temas. As derivadas dependem do aceite institucional |
| D49 | 2026-11-30 | Animação só com os presets do FUSE (`animate-*`, `motion-*`, `v-in-view`), com escalonamento por `motion-delay` e troca de `key` ao filtrar. Sem contagem animada de números. Matrizes não quadradas em Table. Valores dos gráficos escritos fora do tooltip | Animação e gráficos supostos sem conferir a documentação | É o que a documentação do FUSE oferece (conferida em 2026-11-30). O que ela não tem não é imitado |
