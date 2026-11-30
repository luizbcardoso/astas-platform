# Nota: ODS (RF-A17 e RF-D11)

Data: 2026-11-30. Os ODS acompanham os tópicos na dissertação: cada tópico local ganha o perfil dos Objetivos de Desenvolvimento Sustentável dos seus trabalhos, e cada trabalho mostra os seus ODS na dashboard.

Os 17 objetivos são os da [Agenda 2030 da ONU](https://sdgs.un.org/goals) ([em português](https://brasil.un.org/pt-br/sdgs); metas adaptadas ao Brasil pelo [Ipea](https://www.ipea.gov.br/ods/)).

## Como o OpenAlex classifica

- **Classificador:** desde 4 de outubro de 2026, um classificador próprio do OpenAlex, no lugar do Aurora SDG-BERT ([repositório `openalex-sdgs`](https://github.com/ourresearch/openalex-sdgs); [página de ajuda](https://help.openalex.org/data/sdgs/); [anúncio no blog](https://blog.openalex.org/openalexs-sdg-tags-are-now-right-7-times-in-10-up-from-3/)).
- **Como foi feito:**
  1. um LLM julgou, objetivo por objetivo, cerca de 200 mil trabalhos;
  2. uma camada de 17 linhas × 1.024 pesos aprendeu esses julgamentos;
  3. a entrada da camada é o vetor do [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) (Apache-2.0) sobre `Title: … Abstract: … Venue: …`, cortado em 2.000 caracteres e sem prefixo de instrução.
- **Licença:** código MIT; dados e pesos CC0.
- **Resultado publicado (2.000 trabalhos julgados):** F1 de 0,70 contra 0,29 do Aurora, com precisão de 0,68 e revocação de 0,72.
- **Score:** vai de 0 a 1 e mede confiança, não probabilidade. O objetivo é marcado com 0,4 ou mais.
- **Mudança que importa para o PPGNano:** "um novo dispositivo, material ou método não é, por si só, ODS 9". O ODS 9 continua entre os mais fracos (F1 abaixo de 0,50).

## Roda local

**Sim.** As teses do TEDE não estão no OpenAlex, mas o classificador roda na máquina:
- `classifier/embed.py` gera os vetores com os pesos abertos;
- `classifier/head` aplica a camada.

O modelo de embedding tem 0,6 B de parâmetros e cabe em cerca de 1 GB de GPU, então roda até na CPU.

O próprio repositório avisa que ainda não mediu quanto os vetores locais diferem dos que o OpenAlex calcula em produção. Por isso o ASTAS mede isso: classifica localmente uma amostra de trabalhos do OpenAlex com a pegada do PPGNano e compara com o campo `sustainable_development_goals` que a API devolve.

**Entrada no ASTAS:**
- título e resumo em inglês (os da entrada A);
- o `Venue` vazio ou com o nome do programa, a decidir pela comparação acima.

**Conferência:** uma amostra de 30 trabalhos lida por um LLM local e por uma pessoa, com a concordância medida, como nas facetas.

## O que a dashboard mostra (RF-D11)

| Onde | O quê |
|---|---|
| Trabalho | Selos com número e nome de cada ODS marcado ([Badge](https://fuseui.overclk.tech/components/badge.md)) |
| Tópico | Distribuição dos ODS dos trabalhos do tópico ([Bar List](https://fuseui.overclk.tech/charts/bar-list.md)) |
| Início | Cartão "ODS do programa" com os principais objetivos |
| Mundo | ODS do programa contra o perfil mundial e brasileiro da pegada (API do OpenAlex, `group_by=sustainable_development_goals.id`) |
| Como foi feito | Como a marcação é feita e o aviso de que é automática |

Os ícones e cores oficiais dos ODS só entram depois de lidas as diretrizes de uso da ONU ([material de comunicação](https://www.un.org/sustainabledevelopment/news/communications-material/)). Até lá, os selos levam só o número e o nome.

## Primeira olhada (2026-11-30)

Consulta: trabalhos de instituições brasileiras com "nanoparticles" no título, agrupados por ODS na API do OpenAlex. É um indício do perfil da área, e não do PPGNano.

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

Esta é uma justificativa do autor, e não uma classificação automática.

| ODS e meta | Por quê |
|---|---|
| **9.5** Fortalecer a pesquisa científica | Dá ao programa um mapa da própria produção e da sua posição no mundo, para a autoavaliação e o planejamento |
| **16.10** Acesso público à informação | Torna navegável e pública a produção que já está no TEDE, sem login |
| **4** Educação de qualidade | Ajuda ingressantes e candidatos a entender as linhas do programa antes de escolher tema e orientador |
