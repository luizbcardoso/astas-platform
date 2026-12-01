# Nota: ODS (RF-A17 e RF-D11)

Data: 2026-12-01. Os ODS vêm junto com a classificação do OpenAlex (etapa 7), depois dos tópicos. O modelo vem pronto. O trabalho do ASTAS é rodar o modelo, validá-lo com os mesmos testes dos outros algoritmos e com duas perguntas do questionário, e mostrar as marcações como uma etiqueta discreta. Os trabalhos são agrupados por ODS só dentro do programa, sem comparação com trabalhos de fora (D65).

## O modelo

- **Classificador:** próprio do OpenAlex desde 4 de outubro de 2026 ([repositório `openalex-sdgs`](https://github.com/ourresearch/openalex-sdgs); [página de ajuda](https://help.openalex.org/data/sdgs/)). O código é MIT; os dados e os pesos são CC0.
- **Como funciona:**
  - o vetor do [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) sobre o texto `Title: … Abstract: …` (até 2.000 caracteres) passa por uma camada de 17 objetivos;
  - cada objetivo recebe um score de 0 a 1; as análises usam o corte de 0,4, o padrão do OpenAlex, e a dashboard mostra só a partir de 0,5 (D75), porque entre 0,4 e 0,5 o acerto publicado é de 34%;
  - no ASTAS, o campo `Venue` vai vazio.
- **Onde roda:** localmente, cabe em cerca de 1 GB de GPU ou roda na CPU.
- **Objetivos:** só os 17 que o modelo prevê. O ODS 18 brasileiro (Igualdade Étnico-Racial) não é previsto.

### De onde vem o "acerta 7 em 10"

O título é do [anúncio no blog](https://blog.openalex.org/openalexs-sdg-tags-are-now-right-7-times-in-10-up-from-3/), e os números estão nos [benchmarks](https://github.com/ourresearch/openalex-sdgs/blob/main/benchmarks/README.md):

- **Comitê de LLMs:**
  - 2.000 trabalhos sorteados do OpenAlex, com gabarito dado por dois LLMs (Claude Opus 5.5 e GPT-6.1 Sol), pela rubrica `harness/rubric.py`;
  - F1 de 0,70 (0,67–0,73), contra 0,29 do classificador antigo.
- **Pesquisadores ([Aurora survey](https://doi.org/10.5281/zenodo.3813230)):** com 244 pesquisadores julgando, o F1 foi de 75,5 contra 63,6 do antigo.
- **Fraquezas:**
  - os ODS 9, 10, 12, 14 e 17 ficam abaixo de 0,50;
  - as marcações com score entre 0,4 e 0,5 acertam 34% das vezes.
- **Domínio:** nenhuma das duas avaliações é de nanociências. Por isso o ASTAS mede no próprio corpus.

Esses números entram na dissertação como referência, ao lado dos números medidos pelo ASTAS.

## Nomes

| Nº | Português (adaptação do [Ipea](https://www.ipea.gov.br/ods/)) | Inglês (como o [OpenAlex](https://api.openalex.org/sdgs) devolve) |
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

Os nomes foram conferidos em 2026-12-01 e ficam em `config/sdgs.yaml`, junto com a cor de cada objetivo.

## Validação quantitativa (os mesmos testes dos outros algoritmos)

| Teste | Como | Métrica |
|---|---|---|
| Instalação | `python -m classifier.head --check` refaz os scores publicados | igual ao publicado |
| Consistência | 3 execuções completas, em processos separados; o score final é a média das 3 | parte dos trabalhos com o mesmo conjunto de ODS nas 3 execuções; [Jaccard](https://doi.org/10.1111/j.1469-8137.1912.tb05611.x) médio entre as execuções; maior diferença de score |
| Disponibilidade (cobertura) | Trabalhos com título e resumo em inglês e com pelo menos 1 ODS marcado | % de trabalhos com texto; % com ODS; média de ODS por trabalho |
| Diversidade | Distribuição dos ODS no programa e em cada tópico | número de objetivos presentes; entropia de [Shannon](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x) normalizada ([Pielou](https://doi.org/10.1016/0022-5193(66)90013-0)) |
| Concordância | Amostra de 30 trabalhos julgada por um LLM local com a rubrica do OpenAlex (`harness/rubric.py`), como nas facetas | precisão, revocação e F1 contra o juiz; kappa |

Os resultados ficam lado a lado com os números publicados pelo OpenAlex. As variações de score entre execuções na GPU são esperadas (veja a nota de reprodutibilidade do [PyTorch](https://docs.pytorch.org/docs/stable/notes/randomness.html)), e por isso o score final é a média.

## Validação qualitativa

Duas perguntas no bloco de ODS do questionário (`03_metodo.md`), respondidas na escala de concordância.

## Na dashboard (RF-D11)

| Onde | O quê |
|---|---|
| Trabalho | Etiquetas logo depois do título ("ODS 13 · Clima"), com o ponto na cor oficial, o nome completo no `aria-label` e, abaixo, "Marcados automaticamente por IA; pode haver erros". Só objetivos com score a partir de 0,5 (D75) |
| Tópico | Distribuição dos ODS dos trabalhos do tópico ([Bar List](https://fuseui.overclk.tech/charts/bar-list.md)) |
| Início | Cartão "ODS do programa" |
| Trabalhos | Filtro por ODS |
| Como foi feito | Como a marcação é feita, o aviso de que é automática e os números da validação |

**Sem ícones oficiais:** não se usam os ícones nem a roda dos ODS, só etiquetas de texto com cor. As [diretrizes da ONU](https://www.un.org/sustainabledevelopment/wp-content/uploads/2023/09/E_SDG_Guidelines_Sep20238.pdf), lidas em 2026-12-01, valem para o logo, a roda e os ícones. O uso informativo deles também não exige permissão, se algum dia forem usados.

**Cores:**
- As cores são as oficiais de cada objetivo, tiradas das diretrizes (p. 43 em diante): 1 `#E5243B`, 2 `#DDA63A`, 3 `#4C9F38`, 4 `#C5192D`, 5 `#FF3A21`, 6 `#26BDE2`, 7 `#FCC30B`, 8 `#A21942`, 9 `#FD6925`, 10 `#DD1367`, 11 `#FD9D24`, 12 `#BF8B2E`, 13 `#3F7E44`, 14 `#0A97D9`, 15 `#56C02B`, 16 `#00689D`, 17 `#19486A`.
- Algumas cores claras (como a do 7) não dão contraste com texto branco. Por isso a etiqueta usa a cor como fundo suave ou como ponto, com o texto na cor normal, conferido pelo validador e pelas capturas.
- A cor nunca aparece sozinha: o número vai sempre junto.

## O ASTAS e os ODS (para a página "Como foi feito" e para o artigo)

É uma justificativa do autor, e não uma classificação automática.

| ODS e meta | Por quê |
|---|---|
| **9.5** Fortalecer a pesquisa científica | Dá ao programa um mapa da própria produção, para a autoavaliação e o planejamento |
| **16.10** Acesso público à informação | Torna navegável e pública a produção que já está no TEDE, sem login |
| **4** Educação de qualidade | Ajuda ingressantes e candidatos a entender as linhas do programa antes de escolher tema e orientador |
