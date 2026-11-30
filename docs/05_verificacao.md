# 05 Verificação em duas frentes

Data: 2026-11-29. Rascunho de método: os números entram nas etapas 5 a 11. Fontes em `docs/referencias.md`.

O ASTAS é verificado de dois jeitos:

- **Quantitativo:** o próprio sistema calcula as métricas do modelo.
- **Qualitativo:** a comunidade do programa avalia o sistema pelo questionário.

As duas frentes se encontram **por tópico**. Cada tópico tem métricas calculadas e notas humanas, e a correlação entre elas é o elo da defesa.

## Frente quantitativa (RF-A11)

| Métrica | O que mede | Melhor | Fonte |
|---|---|---|---|
| NPMI interno | Quanto as palavras principais aparecem juntas nos próprios textos | maior | Lau et al. (2014) |
| NPMI externo | O mesmo, num corpus de referência da OpenAlex | maior | Lau et al. (2014) |
| C_V | Coerência por janela deslizante | maior | Röder et al. (2015) |
| Diversidade | Parte de palavras distintas entre as 25 principais de todos os tópicos | maior | Dieng et al. (2020) |
| Cobertura | Parte das obras que recebem tópico | maior | Artigo 2 |
| Silhueta | Separação dos grupos, medida com SPECTER2 (que nenhum modelo usa) | maior | Rousseeuw (1987) |
| Estabilidade | ARI entre sementes e entre amostras bootstrap | maior | Hubert e Arabie (1985); Hosseiny Marani e Baumer (2024) |
| Lift no texto completo | Quanto os vizinhos pelo texto completo caem no mesmo tópico, comparado ao acaso | maior | Artigo 2 |
| AMI com orientadores | Concordância com o orientador principal | maior | Vinh et al. (2010) |
| AMI com a OpenAlex | Concordância nos 4 níveis, medida só depois da escolha | informativo | Vinh et al. (2010) |
| Nota de LLMs | Nota de 1 a 3 dada por dois modelos às palavras de cada tópico, com alfa de Krippendorff entre eles | maior | Stammbach et al. (2023); Hayes e Krippendorff (2007) |
| Reatribuição por rótulo | Acurácia e kappa ao reclassificar as obras só pelos rótulos | maior | Cohen (1960); Artigo 2 |
| Precisão@10 | Literatura relacionada pertinente entre os 10 primeiros | maior | Järvelin e Kekäläinen (2002) |

Tudo é calculado **por tópico** e também no total. O Artigo 2 já mostrou as armadilhas, e elas entram no método:

- **Métricas automáticas podem preferir mapas grossos** (Hoyle et al., 2021). Por isso há limiares de diversidade e de número efetivo de tópicos.
- **Coerência interna é medida no próprio texto do modelo.** Por isso a referência externa entra junto.
- **LLMs como juízes são instáveis** (Bavaresco et al., 2025; Baumann et al., 2025). Por isso a nota entra como um critério entre vários, nunca como juiz final.

## Frente qualitativa: questionário v2 (rascunho)

A base é o instrumento enviado ao CEP (blocos A a E), com duas mudanças:

1. **Bloco A sem a lista de linhas oficiais**, que não existe. No lugar entra a área de formação de base, tirada da lista do edital do PPGNano. O coletor busca essa lista na etapa 3.
2. **Bloco B ligado ao catálogo de tópicos da versão publicada.** É ele que permite comparar a resposta com o que o sistema calculou.

### Bloco A, perfil (sem identificação)
- Vínculo: discente de mestrado, discente de doutorado, egresso(a), docente orientador(a) ou coorientador(a).
- Área de formação de base: a união das listas de mestrado e doutorado do edital do PPGNano, mais "Outra (áreas afins)". A lista está em `config/areas_formacao.yaml`, com a fonte.
- Tempo de vínculo.
- Função na coordenação ou no colegiado: sim, não ou prefiro não informar.

### Bloco B, sua pesquisa nos tópicos
- "Qual(is) tópico(s) mais se aproxima(m) da sua pesquisa?" Lista T01…Tn com os rótulos, até 2 escolhas, mais a opção **"Nenhum representa a minha pesquisa"**.
- Para o tópico escolhido (escala de 1 a 5, de discordo totalmente a concordo totalmente):
  1. Este tópico existe de fato na produção do programa.
  2. Este tópico representa bem a minha pesquisa (de fraco a forte).
  3. O rótulo descreve bem o tópico.
  4. Os termos e os trabalhos listados fazem sentido para o tópico.
  5. O equivalente mundial (OpenAlex) mostrado faz sentido.
- Aberta e opcional: "Que nome você daria a este tópico?"

### Bloco C, visão geral (igual ao CEP)
Fidelidade do conjunto, temas ausentes, evolução no tempo, utilidade para ingressantes e utilidade para a autoavaliação.

### Bloco D, usabilidade
SUS, com 10 itens (Brooke, 1996). O escore é interpretado segundo Bangor et al. (2008).

### Bloco E, campos opcionais "Outros"
Sugestões sobre a interface, tópico faltando, recomendações e comentários livres.

### Situação no CEP (2026-11-30)
Os documentos da pendência (termo de confidencialidade e autorização da coordenação) foram assinados e reenviados pelo Luiz. O projeto aguarda o parecer. O questionário só é enviado aos participantes depois da aprovação.

### Piloto
O piloto é feito pelo Luiz e pelo orientador, que são da equipe da pesquisa e não precisam de aprovação para isso, antes do parecer do CEP. Ele serve para testar o formulário, o fluxo dashboard → formulário e o painel de análise (RF-A16). As respostas do piloto ficam marcadas como piloto e não entram nos resultados. A versão final do questionário só é fechada depois do piloto e do parecer.

### Análise (painel RF-A16, só na instância local; RNF08)

| Análise | Uso |
|---|---|
| Mediana, intervalo interquartil e parte de 4 e 5 por item e por tópico | Tópico validado se a mediana for ≥ 4 e ≥ 70% das respostas forem 4 ou 5 (limiar do CEP, revisável) |
| Contagem de "nenhum representa" | Lacuna de cobertura do modelo |
| Alfa de Krippendorff ordinal entre quem avaliou o mesmo tópico | Concordância entre avaliadores |
| Kruskal-Wallis por vínculo e por área de formação | Diferenças entre perfis |
| Escore SUS | Usabilidade |
| **Spearman entre a nota humana de cada tópico e cada métrica do mesmo tópico** | Elo entre as duas frentes: diz quais métricas acompanham o julgamento da comunidade |
| Análise de conteúdo das respostas abertas | Interpretar as discordâncias (Bardin, 2016) |

Nenhum subgrupo com menos de 3 respondentes é divulgado.

## Literatura relacionada (RF-A09): algoritmo proposto

O algoritmo será validado e documentado na etapa 8, com as fontes conferidas.

1. **Candidatos.** Para cada tópico local, buscar os artigos e revisões da sua pegada na OpenAlex (filtro por topic id e período). Somar uma busca textual com os termos e facetas do tópico. O corpus de referência do Artigo 2 (18.400 resumos) é aproveitado e fica em cache.
2. **Representação.** BGE-M3 do título e do resumo de cada candidato. O tópico é representado pelo centroide das suas obras e cada obra pelo próprio vetor.
3. **Pontuação híbrida.** `s = a·cosseno + b·BM25(termos do tópico) + c·sobreposição de tópicos OpenAlex`. Os pesos são ajustados num conjunto pequeno de validação. Citações normalizadas por ano servem só para desempate, e quase-duplicatas são removidas.
4. **Saída.** Os N primeiros por tópico e por obra, com o motivo: termos em comum, tópico OpenAlex em comum e similaridade.
5. **Avaliação.** Precisão@10 julgada por dois LLMs, com concordância medida, e uma amostra lida pelo Luiz. O resultado é comparado com duas linhas de base: só busca textual e só semântica.
6. **Custo.** Respostas da API em cache e uma única chave, dentro da cota diária.
