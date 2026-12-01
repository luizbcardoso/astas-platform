# Questionário (rascunho pronto para o Google Forms)

Data: 2026-12-01, revisado na mesma data após a revisão de usabilidade (D64, D66, D74, D75). Este arquivo é a **fonte única** do texto das perguntas. O `03_metodo.md` descreve o método e aponta para cá; o `config/questionario.yaml` repete os textos exatos para a leitura do CSV.

## O que o agente precisa saber

1. Vai haver um questionário no **Google Forms**, com um link que o Luiz cola no admin (RF-D09).
2. As respostas saem num **CSV** (Respostas → Mais → Baixar respostas (.csv)).
3. O agente constrói **uma página no admin** que lê esse CSV e gera **gráficos e um relatório simples** para a avaliação qualitativa, exportável **como PDF pela impressão do navegador**. O detalhe está na seção "Página do questionário no admin", no fim deste arquivo.
4. **Teste:**
   - o Luiz e o orientador respondem ao formulário;
   - o agente junta a esse CSV respostas aleatórias num arquivo temporário fora do repositório e gera o relatório;
   - o Luiz revisa;
   - o arquivo é apagado (D60). Nem os dados aleatórios nem o código que os gera entram no git.
5. **As perguntas abaixo são o rascunho atual.** O Luiz pode trocá-las com o agente; a troca muda só este arquivo e o `config/questionario.yaml`, e não o código.

**Base da coleta:** a dashboard do PPGNano (`/dashboard/ppgnano`), com a versão congelada (T01…Tn) e os ODS. O link enviado aos participantes aponta direto para ela, e não para a lista de programas.

**Fluxo:**
1. O Luiz e o orientador testam o formulário e a dashboard.
2. O retorno dos dois volta para o Claude, que fecha a versão final.
3. O formulário só é enviado depois da aprovação do CEP.

**Dois caminhos de entrada:**
- **Pelo link do formulário:** a descrição, antes do consentimento, pede para abrir a dashboard **em outra aba**. No celular, sair do Forms pode recarregar a página e perder o que já foi respondido.
- **Pela dashboard:** o convite "Avaliar os tópicos (5 min)" fica no topo e no rodapé, no fim de cada tópico e no fim da busca, sem janela que interrompa (`04_interface.md`).

Os dois caminhos levam ao mesmo formulário, que começa pelo consentimento.

**Configuração do formulário:**
- não coletar e-mail;
- não limitar a uma resposta, porque isso exigiria login;
- só o consentimento é obrigatório; todas as outras perguntas são opcionais;
- cada afirmação é uma pergunta de **Múltipla escolha** separada, e não uma grade. No celular, uma grade de 6 colunas pode exigir rolagem para o lado ([guia](https://www.pipiform.com/blog/google-forms-multiple-choice-grid-iphone/));
- depois que a coleta abrir, **não editar o texto das perguntas**: a leitura do CSV depende dele;
- o texto marcado como *Ajuda* vai no campo de descrição da pergunta, e não no título: o CSV usa só o título;
- o formulário é só em português, porque os participantes são do PPGNano.

**Escala de todas as afirmações**, sempre nesta ordem:
1. Discordo totalmente
2. Discordo
3. Nem concordo nem discordo
4. Concordo
5. Concordo totalmente
6. Não sei avaliar / não vi

A última opção fica separada do ponto neutro: quem não conhece o assunto, ou não viu aquela parte, não precisa marcar o meio da escala ([Krosnick et al., 2002](https://doi.org/10.1086/341394)).

---

## Título e descrição

**Título:** Avaliação do ASTAS: tópicos de pesquisa do PPGNano

**Descrição:** Esta pesquisa avalia se o ASTAS, um sistema que organiza automaticamente as teses e dissertações do PPGNano em tópicos, representa bem as áreas de pesquisa do programa. Leva cerca de 10 minutos: alguns para explorar o sistema e cerca de 5 para responder. Não pedimos nome nem e-mail, e todas as perguntas, exceto o consentimento, são opcionais.

**Antes de responder, abra o ASTAS em outra aba: https://astas.overclk.tech/dashboard/ppgnano.** Explore por alguns minutos (use a busca com palavras da sua área, por exemplo "curcumina" ou "nanotubos") e depois volte a esta aba.

## Seção 0. Consentimento

Texto: *(colar o TCLE aprovado pelo CEP)*

| Código | Pergunta | Tipo | Opções |
|---|---|---|---|
| C0 | Li o termo e concordo em participar | Múltipla escolha, obrigatória | Sim, concordo → seção 1 · Não concordo → enviar formulário |

## Seção 1. Sobre você

| Código | Pergunta | Tipo | Opções |
|---|---|---|---|
| P1 | Qual é a sua relação com o PPGNano? *(Ajuda: se tiver mais de uma, escolha a principal.)* | Múltipla escolha | Discente de mestrado · Discente de doutorado · Egresso(a) · Docente do programa · Docente de outro programa ou instituição · Coordenação ou gestão · Outra relação |
| P2 | Qual é a sua área de formação? *(Ajuda: a da sua graduação principal.)* | Lista suspensa | Biomedicina · Bioquímica · Ciência da Computação · Ciências Biológicas · Ciências da Saúde e da Vida · Ciências Farmacêuticas · Enfermagem · Engenharias · Farmacologia · Farmácia · Física · Física Médica · Fisioterapia · Matemática · Medicina · Nanociências · Nutrição · Odontologia · Psicologia · Química · Radiologia · Sistemas de Informação · Outra (áreas afins) |

As áreas vêm do edital do programa (`config/areas_formacao.yaml`). O relatório as agrupa em 5 grandes áreas, para ninguém ser identificado (D75).

## Seção 2. Sua área no sistema

Texto: Se ainda não explorou o sistema, abra o link da descrição em outra aba antes de continuar. Use a busca com palavras da sua área de pesquisa e veja em quais tópicos ela aparece. Se você ainda não tem uma área definida, escolha uma que você conheça ou avalie o conjunto.

| Código | Pergunta | Tipo | Opções |
|---|---|---|---|
| TOP0 | Qual tópico mais se aproxima da sua área de pesquisa ou de uma área que você conhece? *(Ajuda: o código, T01, T02…, aparece em cada tópico do sistema.)* | Múltipla escolha, com "Ir para a seção com base na resposta" | Tópicos T01…Tn → seção 3 · Última opção → seção 4 |

As opções de TOP0 são os tópicos da versão congelada, no formato "T01: rótulo", copiados da página Tópicos no dia do congelamento. A última opção é "Ainda não tenho área definida / prefiro avaliar o conjunto".

## Seção 3. O tópico que você escolheu

| Código | Afirmação |
|---|---|
| TOP1 | Este tópico representa bem a área de pesquisa que você escolheu. |
| TOP2 | O nome do tópico descreve bem o tema. |
| TOP3 | A maioria dos trabalhos que vi neste tópico combina com ele. |
| TOP4 | Os temas da literatura mundial ligados a este tópico (bloco "Este tópico no mundo", na página do tópico) combinam com ele. |

## Seção 4. Agora pense em todos os tópicos juntos

| Código | Afirmação |
|---|---|
| ALL1 | Juntos, os tópicos representam bem o que se pesquisa no programa. |
| ALL2 | Os tópicos cobrem os temas importantes do programa. |
| ALL3 | Os tópicos ajudam a entender do que trata a pesquisa do programa. |

| Código | Pergunta | Tipo |
|---|---|---|
| ALL2a | Se faltou algum tema, qual? | Resposta curta, opcional |

## Seção 5. Objetivos de Desenvolvimento Sustentável (ODS)

Texto: Os ODS aparecem como etiquetas coloridas na página de cada trabalho. Se você não abriu nenhum trabalho, marque "Não sei avaliar / não vi" ou pule esta seção.

| Código | Afirmação |
|---|---|
| ODS1 | Nos trabalhos que abri, os ODS marcados combinam com o assunto do trabalho. |
| ODS2 | Ver os ODS ajuda a entender como o programa contribui para o desenvolvimento sustentável. |

## Seção 6. Comentário

| Código | Pergunta | Tipo |
|---|---|---|
| F1 | Quer comentar algo? Sugestões, dificuldades ou o que achou dos tópicos. | Parágrafo |

**Mensagem de confirmação:** Obrigado pela participação! Suas respostas não pedem identificação e serão analisadas apenas em conjunto.

---

## Antes de enviar

- [ ] Colar o TCLE na versão aprovada pelo CEP.
- [ ] Copiar os rótulos T01…Tn da versão congelada para a pergunta TOP0.
- [ ] Conferir as ramificações: C0 "Não" encerra; a última opção de TOP0 pula para a seção 4.
- [ ] Teste do Luiz e do orientador, num celular real (inclusive abrindo pelo WhatsApp) e num computador; conferir que nenhuma pergunta precisa de rolagem para o lado; retorno repassado ao Claude.
- [ ] Enviar uma resposta de teste, baixar o CSV, conferir as colunas contra o `config/questionario.yaml` e apagar a resposta de teste.
- [ ] Colar o link do formulário no admin (RF-D09), para os convites "Avaliar os tópicos" aparecerem na dashboard.

## Livro de códigos (`config/questionario.yaml`, D66)

| Pergunta | Código | Valores |
|---|---|---|
| Carimbo de data/hora | `timestamp` | data |
| C0 | `consent` | Sim / Não; quem não concordou sai de **toda** a análise |
| P1 | `role` | 7 categorias |
| P2 | `training_area` | 23 categorias, agrupadas em 5 no relatório |
| TOP0 | `TOP0` | T01…Tn, ou `none` |
| TOP1–TOP4, ALL1–ALL3, ODS1–ODS2 | os mesmos códigos | 1 a 5; "Não sei avaliar / não vi" e vazio contam à parte |
| ALL2a, F1 | `ALL2a`, `comment` | texto |

## Página do questionário no admin (RF-A16, D74)

**Entrada:**
- o admin envia o CSV do Forms;
- o arquivo é lido na hora, em memória, e não é guardado no banco nem no disco; para ver de novo, envia de novo;
- a leitura segue o `config/questionario.yaml`:
  - cada coluna é reconhecida pelo texto exato da pergunta;
  - cada rótulo da escala vira de 1 a 5;
  - "Não sei avaliar / não vi" e vazio contam à parte;
  - uma coluna desconhecida gera um erro legível, com as colunas esperadas e as recebidas lado a lado.

**Cabeçalho do relatório:**
- período da coleta (primeira e última resposta);
- versão publicada avaliada;
- data do livro de códigos;
- total de respostas;
- a frase "Respostas sem consentimento foram excluídas de toda a análise".

**O que mostra, de cima para baixo:**
1. **Resumo:**
   - total de respostas;
   - quantas por função e por grande área de formação (Bar List com os números escritos);
   - quantas escolheram cada tópico e quantas avaliaram só o conjunto.
2. **Por afirmação**, agrupadas por seção (tópico, conjunto, ODS):
   - barras empilhadas divergentes, centradas no neutro ([Heiberger e Robbins, 2014](https://doi.org/10.18637/jss.v057.i05));
   - à direita, uma barra cinza separada para "Não sei avaliar / não vi" e sem resposta;
   - os números escritos em cada parte ("3 de 5 (60%)") e o n ao lado de cada barra;
   - uma tabela com n, mediana, intervalo interquartil, % de "concordo" mais "concordo totalmente", "não sei / não vi" e a taxa de resposta (a seção 3 só aparece para quem escolheu um tópico).
3. **Por tópico:** uma tabela compacta para TOP1 a TOP4, uma linha por tópico escolhido.
4. **Por perfil:** as barras da seção 4 separadas por função e por grande área.
5. **Elo com as métricas** (da versão congelada que os participantes viram): só aparece se pelo menos 5 tópicos tiverem 3 ou mais avaliações. É uma tabela lado a lado (mediana humana e cada métrica do tópico), mais o Spearman com o n e a nota "exploratório, sem teste de significância".
6. **Temas que faltaram (ALL2a) e comentários (F1):** texto puro, sem formatação (o conteúdo vem de fora). Ficam agrupados por tópico só quando o grupo tem pelo menos 3 respostas; senão, numa lista única.

**Regras de anonimato:**
- nenhuma célula, recorte ou cruzamento com menos de 3 respostas aparece; no lugar, aparece "menos de 3";
- "Coordenação ou gestão" é somada a "Docente do programa";
- as 23 áreas de formação viram 5 grandes áreas (`config/areas_formacao.yaml`);
- os comentários vão para o PDF só se a opção "Incluir comentários no PDF" estiver ligada; antes de imprimir, o aviso diz: "Revise os comentários: retire nomes ou detalhes que identifiquem alguém."

**Outras regras:**
- os números aparecem escritos, sem depender de passar o mouse;
- os gráficos usam os componentes do FUSE, ou a mesma biblioteca que ele usa por dentro.

**Exportar:**
- o botão "Imprimir / salvar em PDF" chama a impressão do navegador (`window.print()`);
- a folha de estilo de impressão (`@media print`):
  - esconde a navegação;
  - usa página A4;
  - força o tema claro e mantém as cores (`color-scheme: light`, `print-color-adjust: exact`);
  - evita cortar um gráfico entre páginas (`break-inside: avoid`);
  - repete o cabeçalho do relatório;
  - não tem animação.

**Testes (E11-02):** um CSV pequeno com valores conhecidos, montado à mão dentro dos testes, confere:
- as medianas, os percentuais e a contagem de "não sei / não vi";
- a exclusão de quem não concordou;
- o erro de coluna desconhecida;
- a regra de menos de 3 em células e cruzamentos.

**Limites, para o relatório e a dissertação:**
- sem login, respostas duplicadas não podem ser detectadas;
- todas as afirmações são positivas, o que pode inflar a concordância (viés de aquiescência); por isso as afirmações são concretas;
- quem responde já viu os tópicos e os ODS que avalia.
