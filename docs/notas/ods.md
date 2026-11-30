# Nota: ODS (bônus, não faz parte do núcleo)

Data: 2026-11-30. Ideia para a escrita dos artigos e, se sobrar tempo, para a dashboard. Não entra no caminho crítico.

## O que são e onde o ASTAS toca neles

Os 17 Objetivos de Desenvolvimento Sustentável da [Agenda 2030 da ONU](https://sdgs.un.org/goals) ([versão em português](https://brasil.un.org/pt-br/sdgs); metas adaptadas ao Brasil pelo [Ipea](https://www.ipea.gov.br/ods/)).

**Dois usos possíveis:**
1. **A produção do programa por ODS:** quais objetivos as dissertações e teses do PPGNano tocam, e como isso mudou no tempo. É um retrato útil para a autoavaliação do programa e para o texto do artigo.
2. **O próprio ASTAS:** encaixa sobretudo no ODS 9, meta 9.5 (fortalecer a pesquisa científica), e no ODS 4 (educação de qualidade), por apoiar a pós-graduação e os ingressantes. Serve para a justificativa do artigo, sem exagero.

## Como o OpenAlex classifica

- Cada trabalho traz o campo `sustainable_development_goals`, com `id`, `display_name` e `score` ([objeto Work](https://help.openalex.org/api-entities/works/work-object)).
- **Desde outubro de 2026** ([SDGs no OpenAlex](https://help.openalex.org/data/sdgs/)):
  - o OpenAlex usa um classificador próprio, no lugar do Aurora;
  - um LLM julgou, objetivo por objetivo, cerca de 200 mil títulos e resumos, e um classificador pequeno foi treinado nesses julgamentos;
  - um trabalho recebe o ODS quando o `score` é pelo menos 0,4.
- **Confiança:** o `score` não é uma probabilidade. Entre 0,4 e 0,7, cerca de metade das marcações estava certa; acima de 0,9, cerca de 8 em 10.
- **Consultas:**
  - lista dos 17 objetivos: [api.openalex.org/sdgs](https://api.openalex.org/sdgs);
  - trabalhos de um objetivo: `filter=sustainable_development_goals.id:3`.

## Primeira olhada (2026-11-30)

Consulta: trabalhos com instituição brasileira e "nanoparticles" no título, agrupados por ODS (`group_by=sustainable_development_goals.id`). É só um indício do perfil da área, e não do PPGNano.

| ODS | Trabalhos |
|---|---|
| 3. Saúde e bem-estar | 4.487 |
| 12. Consumo e produção responsáveis | 875 |
| 6. Água potável e saneamento | 644 |
| 7. Energia limpa e acessível | 463 |
| 2. Fome zero | 454 |
| 9. Indústria, inovação e infraestrutura | 61 |
| 13. Ação contra a mudança do clima | 60 |

Pelo perfil do PPGNano, que é muito ligado a saúde e nanomedicina, o ODS 3 deve dominar, seguido de 6, 7 e 12. Isso só se confirma classificando os trabalhos do programa.

## Como aplicar nos trabalhos do PPGNano

As teses e dissertações do TEDE não estão no OpenAlex, então não têm o campo pronto. Duas opções, a decidir se o bônus for feito:
- **Classificador do OpenAlex:** a conferir se é aberto. Hoje só o classificador de tópicos tem repositório público.
- **LLM local:** o mesmo procedimento do OpenAlex (julgamento objetivo por objetivo, a partir de título e resumo), com dois modelos e a concordância medida, como nas facetas.

**Na dashboard:** um cartão "ODS" na página Mundo e uma linha na página do tópico, com o aviso de que a marcação é automática.
