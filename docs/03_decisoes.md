# 03 Decisões

Cada decisão tem data, o que foi escolhido, o que havia antes e o motivo. Serve à seção de metodologia da dissertação.

| # | Data | Decisão | Antes | Motivo |
|---|---|---|---|---|
| D01 | 2026-11-29 | Projeto novo (`astas-platform`) que reúne as três etapas | Três repositórios separados, interface só do PPGNano | Uma plataforma que gera a dashboard a partir dos pipelines, para vários programas. Os repositórios antigos ficam intactos, como registro dos artigos. |
| D02 | 2026-11-29 | Frontend em Vue 3 com FUSE UI; API em FastAPI | Dash 4 com DMC, imitando os tokens do FUSE | O FUSE UI é feito para Vue 3 e Tailwind v4 e é instalado copiando o código dos componentes. No Dash só dava para imitar o visual. O backend continua em Python para reaproveitar o código dos pipelines. |
| D03 | 2026-11-29 | PostgreSQL em Docker | DuckDB somente leitura | Login, configuração, fila de etapas e versões publicadas precisam de escrita concorrente. O DuckDB continua útil para análise, mas não como banco da aplicação. |
| D04 | 2026-11-29 | Painel em caminho oculto, com login; dashboard pública sem login | Sem login nenhum | O painel dispara processamento e publica dados, então precisa de acesso restrito. A parte pública continua sem login e sem rastreamento, como exige o projeto do CEP. |
| D05 | 2026-11-29 | NMF K=10 continua como referência; métodos novos rodam ao lado | Modelo congelado, sem novos estudos | Mantém a reprodução do Artigo 2 e permite melhorar com evidência. |
| D06 | 2026-11-29 | LLM local Qwen3 14B no Ollama; Gemini Flash por API como alternativa | Qwen3 14B só para traduções | Um modelo de 27B quantizado em Q4 ocupa cerca de 17 GB e não cabe nos 16 GB da A4000. O 14B (9,3 GB) cabe inteiro na GPU. |
| D07 | 2026-11-29 | Classificador do OpenAlex na GPU, com a API como alternativa | Os dois usados no Artigo 2 | O volume de chamadas é grande e a máquina tem GPU. Sem GPU, a API do OpenAlex continua funcionando. |
| D08 | 2026-11-29 | O projeto novo substitui o `astas-interface` em astas.overclk.tech quando estiver pronto | `astas-interface` no ar para o questionário | O questionário passa a apontar para `/ppgnano`. Até a troca, o `astas-interface` continua no ar sem mudanças. |
| D09 | 2026-11-29 | Os programas ficam num dicionário fixo dos cinco da UFN | Código do programa como parâmetro | Só existem cinco coleções e elas mudam pouco. Um dicionário é mais simples que um cadastro. |
| D10 | 2026-11-29 | A coleção do TEDE define o programa; o nome histórico serve só para exibição | Nome do programa tal como estava no registro | O mesmo programa aparece com nomes diferentes ao longo do tempo (ex.: "Mestrado Acadêmico em Nanociências" e "Programa de Pós-Graduação em Nanociências"). |
