# Nota: períodos sem registros relevantes no OpenAlex

Data: 2026-11-29. Rascunho para a discussão do artigo final.

## A ideia

Cada trabalho do programa recebe tópicos do OpenAlex (topic, subfield, field, domain). Para cada tópico e cada ano, o ASTAS conta quantos trabalhos do mundo o OpenAlex tem nesse tópico. Às vezes um trabalho local cai num tópico, ou numa combinação de tópicos, que **não tem trabalhos relevantes no OpenAlex naquele período**. Isso indica que o programa pode ter pesquisado o tema antes de ele aparecer na literatura indexada.

Esse é um argumento a favor do sistema: ele mostra temas em que o programa pode ter chegado cedo. Mas é um **indício**, não uma prova de pioneirismo.

## Por que não dá para afirmar "foi o primeiro"

- **Cobertura:** o OpenAlex não indexa tudo. Literatura em português, teses e dissertações, revistas regionais e anais de eventos estão sub-representados. O próprio PPGNano quase não está indexado: em 2026-11-18 eram só 20 dissertações da UFN (`astas-topicmodel/docs/06_openalex.md`).
- **Classificação automática:** os tópicos do OpenAlex são atribuídos por um classificador, tanto aos trabalhos locais quanto aos do mundo. Um erro de classificação, dos dois lados, cria ausências falsas.
- **Granularidade:** com 4.516 tópicos, um tema novo tende a cair num tópico mais amplo e já povoado. A ausência aparece mais em combinações de tópicos ou em períodos curtos do que num tópico isolado.
- **Datas:** o ano de publicação no OpenAlex pode ser o da versão indexada, não o da primeira divulgação. A data local é a da defesa.
- **Ausência de evidência não é evidência de ausência.**

## Como medir e apresentar

1. Para cada tópico local, os tópicos do OpenAlex dos seus trabalhos (pesos do classificador) e, por ano, a contagem mundial em cada um.
2. Um período conta como "sem registros relevantes" quando a contagem mundial fica abaixo de um limiar. O limiar é testado em vários valores (análise de sensibilidade), e o resultado só é relatado se não depender de um valor específico.
3. A mesma conta é feita no nível do subfield, para separar "tema novo" de "tema raro".
4. Na dashboard, o texto fica neutro: "Poucos ou nenhum registro no OpenAlex neste período". Ele vem sempre com o aviso de cobertura, nunca com "primeiro" ou "pioneiro".

## Para o artigo

Pode ser apresentado como uma **capacidade exploratória**: o sistema aponta candidatos a pesquisa precoce, e um especialista confirma ou descarta, por exemplo no questionário ou numa revisão da literatura. O estudo sobre a cobertura do OpenAlex por idioma e tipo de documento deve ser citado. As fontes serão conferidas na etapa 6, antes de entrar no texto.
