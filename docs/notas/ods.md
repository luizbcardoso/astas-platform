# Nota: ODS (RF-A17 e RF-D11)

Data: 2026-12-01. Os ODS são um requisito adicional, feito **depois dos tópicos** (etapa 7b do backlog). O modelo já vem pronto do OpenAlex. O trabalho do ASTAS é **validar** o classificador no domínio do PPGNano e mostrar o resultado. Na dissertação, cada tópico local ganha o perfil dos Objetivos de Desenvolvimento Sustentável dos seus trabalhos.

Os 17 objetivos são os da [Agenda 2030 da ONU](https://sdgs.un.org/goals) ([em português](https://brasil.un.org/pt-br/sdgs); metas adaptadas ao Brasil pelo [Ipea](https://www.ipea.gov.br/ods/)). O Brasil adotou ainda um ODS 18, Igualdade Étnico-Racial ([Movimento Nacional ODS](https://movimentoods.org.br/materiais/)), que o modelo não prevê. Por isso o ASTAS trabalha só com os 17 que o modelo prevê (D63).

## Nomes

- **Português:** a adaptação brasileira do [Ipea](https://www.ipea.gov.br/ods/).
- **Inglês:** o nome que o OpenAlex devolve em [`/sdgs`](https://api.openalex.org/sdgs).

Os dois foram conferidos em 2026-12-01 e ficam na tabela `Sdg` (`name_pt`, `name_en`), carregada de `config/sdgs.yaml`.

| Nº | Português (Ipea) | Inglês (OpenAlex) |
|---|---|---|
| 1 | Erradicação da Pobreza | No poverty |
| 2 | Fome Zero e Agricultura Sustentável | Zero hunger |
| 3 | Saúde e Bem-estar | Good health and well-being |
| 4 | Educação de Qualidade | Quality education |
| 5 | Igualdade de Gênero | Gender equality |
| 6 | Água Potável e Saneamento | Clean water and sanitation |
| 7 | Energia Acessível e Limpa | Affordable and clean energy |
| 8 | Trabalho Decente e Crescimento Econômico | Decent work and economic growth |
| 9 | Indústria, Inovação e Infraestrutura | Industry, innovation and infrastructure |
| 10 | Redução das Desigualdades | Reduced inequalities |
| 11 | Cidades e Comunidades Sustentáveis | Sustainable cities and communities |
| 12 | Consumo e Produção Sustentáveis | Responsible consumption and production |
| 13 | Ação Contra a Mudança Global do Clima | Climate action |
| 14 | Vida na Água | Life below water |
| 15 | Vida Terrestre | Life on land |
| 16 | Paz, Justiça e Instituições Eficazes | Peace, justice, and strong institutions |
| 17 | Parcerias e Meios de Implementação | Partnerships for the goals |

## Como o OpenAlex classifica

- **Classificador:** desde 4 de outubro de 2026 é um classificador próprio do OpenAlex, que substituiu o Aurora SDG-BERT ([repositório `openalex-sdgs`](https://github.com/ourresearch/openalex-sdgs); [página de ajuda](https://help.openalex.org/data/sdgs/); [anúncio no blog](https://blog.openalex.org/openalexs-sdg-tags-are-now-right-7-times-in-10-up-from-3/)).
- **Como foi feito:**
  1. um LLM professor (chamado "Jev" no repositório) julgou cerca de 200 mil trabalhos, objetivo por objetivo;
  2. uma camada de 17 linhas × 1.024 pesos aprendeu esses julgamentos;
  3. a entrada da camada é o vetor do [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) (Apache-2.0) sobre o texto `Title: … Abstract: … Venue: …`, cortado em 2.000 caracteres e sem prefixo de instrução.
- **Licença:** o código é MIT; os dados e os pesos são CC0.
- **Score:** vai de 0 a 1 e mede confiança, não probabilidade. O objetivo é marcado com 0,4 ou mais.
- **Mudança que importa para o PPGNano:** "um novo dispositivo, material ou método não é, por si só, ODS 9".

## De onde vem o "acerta 7 em 10"

A frase é o título do [anúncio no blog](https://blog.openalex.org/openalexs-sdg-tags-are-now-right-7-times-in-10-up-from-3/). Os números estão no [README do repositório](https://github.com/ourresearch/openalex-sdgs) e no [`benchmarks/README.md`](https://github.com/ourresearch/openalex-sdgs/blob/main/benchmarks/README.md). São duas avaliações, e nenhuma foi feita em nanociências.

### 1. Comitê de LLMs (de onde vem o 0,70)

- **Amostra:** 2.000 trabalhos sorteados do OpenAlex inteiro, com 37% só com título e 31% em outra língua que não o inglês; dá 34 mil pares trabalho × objetivo.
- **Gabarito:** feito por LLMs, não por pessoas.
  - Claude Opus 5.5 e GPT-6.1 Sol julgaram os 17 objetivos de cada trabalho contra o texto das metas da ONU, e o Claude Fable 5.1 desempatou.
  - Os dois juízes concordaram em 98,9% das decisões.
  - A rubrica está em `harness/rubric.py`.

| Métrica (limiar 0,4) | Novo (IC 95%) | Aurora |
|---|---|---|
| Precisão | 0,681 (0,65–0,71) | 0,29 |
| Revocação | 0,723 (0,69–0,75) | 0,31 |
| F1 | 0,702 (0,67–0,73) | 0,29 |

- **Por objetivo** ([`data/committee/scores_v2.md`](https://github.com/ourresearch/openalex-sdgs/tree/main/data/committee)):
  - os ODS 9, 10, 12, 14 e 17 ficam com F1 abaixo de 0,50;
  - o 12 é o segundo mais frequente na amostra de nanopartículas (abaixo);
  - os ODS 1, 5, 13, 14 e 17 têm menos de 15 "sim" do comitê e intervalos largos.

### 2. Pesquisadores (Aurora survey)

- **Quem julgou:** 244 pesquisadores, entre 2019 e 2020, disseram se cada artigo contribui para um objetivo ([dados no Zenodo](https://doi.org/10.5281/zenodo.3813230), CC BY 4.0).
- **Resultado:** em 8.767 perguntas com maioria clara, o F1 foi 75,5 para o novo classificador e 63,6 para o Aurora (AUC de 0,748 e 0,607).
- **Viés:** os artigos saíram das buscas do próprio Aurora, o que favorece o classificador antigo.
- **Outro protocolo:** pelo de [Kashnitsky et al. (2024)](https://doi.org/10.1162/qss_a_00304), o Aurora fica à frente (61,4 contra 55,5).

### Calibração: o que o limiar 0,4 significa

Fração dos pares que o comitê marcou como "sim", por faixa de score ([`benchmarks/README.md`](https://github.com/ourresearch/openalex-sdgs/blob/main/benchmarks/README.md)):

| Score | 0,4–0,5 | 0,5–0,6 | 0,6–0,7 | 0,7–0,8 | 0,8–0,9 | 0,9–1,0 |
|---|---|---|---|---|---|---|
| Acerto | 34% | 45% | 56% | 57% | 71% | 86% |

O selo com score perto de 0,4 erra mais do que acerta. Por isso o limiar que a dashboard usa sai da validação abaixo, e não do padrão.

## Validação no ASTAS (etapa 7b)

O agente reproduz o benchmark deles, mede a diferença da rota local e só então julga o PPGNano. Os números do ASTAS vão lado a lado com os publicados.

| Passo | O quê | Como | Saída |
|---|---|---|---|
| V1. Reproduzir | Instalação correta | `python -m classifier.head --check` (refaz os scores com os vetores e pesos publicados) e `python benchmarks/score_committee.py` | F1 0,702 reproduzido |
| V2. Rota local × OpenAlex | O vetor local é igual ao de produção? O repositório diz que isso ainda não foi medido | Amostra da pegada do PPGNano com resumo no OpenAlex: texto refeito com `classifier/fetch_works.py`, vetor local, scores comparados com `sustainable_development_goals` da API; com `Venue` vazio, com o periódico e com o nome do programa | Concordância por objetivo; escolha do `Venue` |
| V3. Domínio PPGNano | O classificador acerta em nanociências? | Amostra estratificada por objetivo e faixa de score dos 244 trabalhos, incluindo trabalhos sem nenhum ODS. Julgada pela **mesma rubrica** (`harness/rubric.py`) por um LLM local e por duas pessoas (o Luiz e mais uma), sem ver o score | Precisão, revocação e F1 por objetivo contra o gabarito humano; kappa entre as pessoas e entre pessoa e LLM; comparação com a tabela do comitê |
| V4. Limiar e exibição | Qual corte e como mostrar | Curva de precisão por faixa de score do V3, comparada com a calibração publicada | Limiar da dashboard; força do selo, se houver |
| V5. Análise | ODS por tópico e período | Agregação dos 244 trabalhos e comparação com o mundo e o Brasil na pegada | Tabelas e figura para a dissertação |

| V6. Questionário | O que acha quem conhece o trabalho | Bloco F (abaixo), depois da coleta | Precisão e revocação por objetivo, comparadas com o V3 |

**Cuidados:**
- o gabarito do OpenAlex é de LLMs, então o V3 precisa de julgamento humano para não comparar LLM com LLM;
- os objetivos com poucos casos no PPGNano entram no relatório com o intervalo, sem conclusão;
- o ODS 9 e o 12 são lidos com atenção especial (fracos no benchmark e prováveis no programa).

## Questionário: bloco F (opcional, D62)

O participante escolhe um trabalho que conhece ou com que trabalhou, não necessariamente o seu, e copia o código da página do trabalho.

| Pergunta | Tipo no Forms | Mede |
|---|---|---|
| F1. Código do trabalho | Resposta curta | Liga a resposta aos ODS e aos tópicos do OpenAlex marcados nesse trabalho |
| F2. Os ODS marcados neste trabalho estão corretos | Escala de 1 a 5 | Opinião geral |
| F3. Quais ODS marcados não deveriam estar | Caixas de seleção (17 e "nenhum") | Precisão por objetivo |
| F4. Quais ODS faltaram | Caixas de seleção (17 e "nenhum") | Revocação por objetivo |
| F5. Qual é o ODS mais relevante para este trabalho | Múltipla escolha (17 e "nenhum") | Melhor relevância, comparada com o ODS de maior score |
| F6. Os tópicos do OpenAlex deste trabalho fazem sentido | Escala de 1 a 5 | A mesma pergunta do bloco B, agora por trabalho |

**Cálculo (RF-A16):**
- com M, os ODS marcados; S, os que "não deveriam estar"; e F, os que "faltaram";
- precisão = (|M| − |S|) / |M|;
- revocação = (|M| − |S|) / (|M| − |S| + |F|);
- os resultados são agregados por objetivo, com intervalo, e comparados com o V3 e com os números publicados pelo OpenAlex.

**Limites:**
- o participante vê os selos antes de responder, o que puxa a avaliação para o que o sistema mostrou; por isso o V3, cego, continua sendo a medida principal;
- a análise só vale para os objetivos com pelo menos 3 respostas.

## O que a dashboard mostra (RF-D11)

| Onde | O quê |
|---|---|
| Trabalho | Um selo por ODS marcado, com número e nome |
| Tópico | Distribuição dos ODS dos trabalhos do tópico ([Bar List](https://fuseui.overclk.tech/charts/bar-list.md)) |
| Início | Cartão "ODS do programa" com os principais objetivos |
| Mundo | ODS do programa contra o perfil mundial e brasileiro da pegada (API do OpenAlex, `group_by=sustainable_development_goals.id`) |
| Como foi feito | Como a marcação é feita, os números da validação (V3) e o aviso de que é automática |

## Ícones e cores: regras da ONU

**Fonte:** as [diretrizes de uso do logo, da roda e dos 17 ícones](https://www.un.org/sustainabledevelopment/wp-content/uploads/2023/09/E_SDG_Guidelines_Sep20238.pdf), versão de setembro de 2023, lidas em 2026-12-01. Os arquivos estão em [Communications materials](https://www.un.org/sustainabledevelopment/news/communications-material/), nas 6 línguas oficiais da ONU. A versão em português está na página [Uso de logomarcas da ONU](https://brasil.un.org/pt-br/80916-uso-de-logomarcas-da-onu), da ONU Brasil (2018).

**O que se aplica ao ASTAS:**
- **Permissão:** o uso informativo, ilustrativo, não comercial e sem arrecadação "não requer permissão prévia" (seção II.2, p. 4). A dashboard é desse tipo. O uso comercial ou para arrecadar recursos exige pedido.
- **Ícones:**
  - podem ser usados juntos ou um a um;
  - quadrado 1:1;
  - ícone branco sobre a cor do objetivo ou sobre preto, o que resolve o tema escuro;
  - versão invertida só sobre fundo branco;
  - não alterar as cores (p. 40–42).
- **Cores oficiais** (p. 43 em diante): 1 `#E5243B`, 2 `#DDA63A`, 3 `#4C9F38`, 4 `#C5192D`, 5 `#FF3A21`, 6 `#26BDE2`, 7 `#FCC30B`, 8 `#A21942`, 9 `#FD6925`, 10 `#DD1367`, 11 `#FD9D24`, 12 `#BF8B2E`, 13 `#3F7E44`, 14 `#0A97D9`, 15 `#56C02B`, 16 `#00689D`, 17 `#19486A`.
- **Proibido:**
  - juntar a roda ou um ícone ao logo do ASTAS, mesmo o provisório;
  - sugerir que a ONU endossa o sistema (seção VI);
  - usar os ícones para autopromoção.
- **Português:** não é língua oficial da ONU, que "não assume responsabilidade" pela tradução (seção VI). Os ícones em português vêm da ONU Brasil, e não são refeitos aqui.

**Como conferir no E10-08:**
1. Abrir a versão mais recente das diretrizes na página de Communications materials. Se houver versão mais nova que a de 2023, ler de novo as seções II, VI e a de ícones.
2. Baixar os ícones oficiais em SVG (inglês) e em português (ONU Brasil), sem editar.
3. Na captura de cada tema, conferir que:
   - o ícone está em quadrado 1:1;
   - as cores batem com a lista acima;
   - nenhum ícone encosta no logo do ASTAS;
   - a página "Como foi feito" diz que a marcação é automática e não endossada pela ONU.

**Cores:** cada ODS tem a sua cor oficial, fixa, nos selos e nos gráficos (D63). Vários pares oficiais são parecidos (2 e 12, 3 e 15, 6 e 14), e por isso a cor nunca aparece sozinha: há sempre o número e o nome ao lado. O agente confere pelo validador e pelas capturas, e o Luiz aprova.

## Primeira olhada (2026-11-30)

**Consulta:** trabalhos de instituições brasileiras com "nanoparticles" no título, agrupados por ODS na API do OpenAlex. É um indício do perfil da área, e não do PPGNano.

| ODS | Trabalhos |
|---|---|
| 3. Saúde e bem-estar | 4.487 |
| 12. Consumo e produção responsáveis | 875 |
| 6. Água potável e saneamento | 644 |
| 7. Energia limpa e acessível | 463 |
| 2. Fome zero | 454 |
| 9. Indústria, inovação e infraestrutura | 61 |
| 13. Ação contra a mudança do clima | 60 |

## O ASTAS e os ODS (para a página "Como foi feito" e para o artigo)

Esta é uma justificativa do autor, e não uma classificação automática. Na página, entra como texto, sem a roda dos ODS ao lado do logo do ASTAS.

| ODS e meta | Por quê |
|---|---|
| **9.5** Fortalecer a pesquisa científica | Dá ao programa um mapa da própria produção e da sua posição no mundo, para a autoavaliação e o planejamento |
| **16.10** Acesso público à informação | Torna navegável e pública a produção que já está no TEDE, sem login |
| **4** Educação de qualidade | Ajuda ingressantes e candidatos a entender as linhas do programa antes de escolher tema e orientador |
