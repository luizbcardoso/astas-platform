# Questionário (rascunho pronto para o Google Forms)

Data: 2026-12-01. Montado a partir de `03_metodo.md` (D64, D66).

**Base da coleta:** a dashboard desta plataforma, em https://astas.overclk.tech/dashboard/ppgnano, com a versão congelada (T01…Tn) e os ODS (D67).

**Fluxo:**
1. O TCLE já foi enviado e está em revisão no CEP.
2. O Luiz e o orientador testam o formulário e a dashboard.
3. O retorno dos dois volta para o Claude, que fecha a versão final.
4. O formulário só é enviado depois da aprovação do CEP.

**Dois caminhos de entrada:** quem recebe o link do formulário é levado à dashboard na seção 2. Quem chega primeiro pela dashboard encontra o convite "Avaliar o sistema" no topo, no rodapé, no fim de cada tópico e no fim da busca, sem janela que interrompa (`04_interface.md`). Os dois caminhos levam ao mesmo formulário, que começa pelo consentimento.

**Configuração do formulário:**
- não coletar e-mail;
- não limitar a uma resposta, o que exigiria login;
- só o consentimento é obrigatório, e todas as outras perguntas são opcionais;
- cada afirmação é uma pergunta de **Múltipla escolha** separada, e não uma grade. No celular, uma grade de 6 colunas pode exigir rolagem para o lado, e o próprio guia sugere trocar matrizes largas por perguntas separadas e testar num celular real ([guia](https://www.pipiform.com/blog/google-forms-multiple-choice-grid-iphone/)).

**Escala de todas as afirmações**, sempre nesta ordem:
1. Discordo totalmente
2. Discordo
3. Nem concordo nem discordo
4. Concordo
5. Concordo totalmente
6. Não sei avaliar

---

## Título e descrição

**Título:** Avaliação do ASTAS: tópicos de pesquisa do PPGNano

**Descrição:** Esta pesquisa avalia se o ASTAS, um sistema que organiza automaticamente as teses e dissertações do PPGNano em tópicos, representa bem as áreas de pesquisa do programa. Leva cerca de 5 minutos. Não pedimos nome nem e-mail, e todas as perguntas, exceto o consentimento, são opcionais.

## Seção 0. Consentimento

Texto: *(colar o TCLE aprovado pelo CEP)*

| Código | Pergunta | Tipo | Opções |
|---|---|---|---|
| C0 | Li o termo e concordo em participar | Múltipla escolha, obrigatória | Sim, concordo → seção 1 · Não concordo → enviar formulário |

## Seção 1. Sobre você

| Código | Pergunta | Tipo | Opções |
|---|---|---|---|
| P1 | Qual é a sua relação com o PPGNano? | Múltipla escolha | Discente de mestrado · Discente de doutorado · Egresso(a) · Docente do programa · Docente externo(a) · Coordenação ou gestão |
| P2 | Qual é a sua área de formação? | Lista suspensa | Biomedicina · Bioquímica · Ciência da Computação · Ciências Biológicas · Ciências da Saúde e da Vida · Ciências Farmacêuticas · Enfermagem · Engenharias · Farmacologia · Farmácia · Física · Física Médica · Fisioterapia · Matemática · Medicina · Nanociências · Nutrição · Odontologia · Psicologia · Química · Radiologia · Sistemas de Informação · Outra (áreas afins) |

As áreas vêm do edital do programa (`config/areas_formacao.yaml`, mestrado e doutorado juntos).

## Seção 2. Explore o sistema

Texto: Abra **https://astas.overclk.tech/dashboard/ppgnano** no celular ou no computador e explore por alguns minutos. Na busca, digite palavras da sua área de pesquisa (por exemplo, "curcumina" ou "nanotubos") e veja em quais tópicos ela aparece. Se você ainda não tem uma área definida, escolha uma que você conheça ou avalie o conjunto.

| Código | Pergunta | Tipo | Opções |
|---|---|---|---|
| T0 | Qual tópico mais se aproxima da sua área de pesquisa ou de uma área que você conhece? | Múltipla escolha, com "Ir para a seção com base na resposta" | Tópicos T01…Tn → seção 3 · Última opção → seção 4 |

As opções de T0 são os tópicos da versão congelada, no formato "T01: rótulo", copiados da página Tópicos no dia do congelamento. A última opção é "Ainda não tenho área definida / prefiro avaliar o conjunto".

## Seção 3. O tópico que você escolheu

| Código | Afirmação |
|---|---|
| T1 | O tópico representa bem essa área de pesquisa. |
| T2 | O nome do tópico descreve bem o tema. |
| T3 | Os trabalhos listados no tópico pertencem a ele. |
| T4 | A ligação do tópico com a literatura mundial (seção Mundo) faz sentido. |

## Seção 4. O conjunto

| Código | Afirmação |
|---|---|
| G1 | Os tópicos, juntos, representam a produção do programa. |
| G2 | Não falta nenhum tema importante do programa. |
| G3 | O sistema ajuda a entender as linhas de pesquisa do programa. |

## Seção 5. ODS (adicional)

| Código | Afirmação |
|---|---|
| S1 | Os ODS marcados nos trabalhos que vi fazem sentido. |
| S2 | Os ODS ajudam a ver a contribuição do programa. |

## Seção 6. Comentário

| Código | Pergunta | Tipo |
|---|---|---|
| F1 | Quer comentar algo? Sugestões, temas que faltaram, dificuldades ou o que achou do sistema. | Parágrafo |

**Mensagem de confirmação:** Obrigado pela participação! As respostas são anônimas e serão analisadas apenas em conjunto.

---

## Antes de enviar

- [ ] Colar o TCLE na versão aprovada pelo CEP.
- [ ] Copiar os rótulos T01…Tn da versão congelada para a pergunta T0.
- [ ] Conferir as ramificações: C0 "Não" encerra; a última opção de T0 pula para a seção 4.
- [ ] Teste do Luiz e do orientador, num celular real e num computador; conferir que nenhuma pergunta precisa de rolagem para o lado; retorno repassado ao Claude.
- [ ] Enviar uma resposta de teste, baixar o CSV (Respostas → Mais → Baixar respostas (.csv)), conferir as colunas e apagar a resposta de teste.
- [ ] Colar o link do formulário no admin (RF-D09), para o botão "Avaliar o sistema" e os convites aparecerem na dashboard.

## Livro de códigos (para o painel, D66; em `config/questionario.yaml`)

| Coluna do CSV (texto da pergunta) | Item | Valores |
|---|---|---|
| Carimbo de data/hora | `timestamp` | data |
| C0 | `consent` | Sim / Não |
| P1 | `role` | 6 categorias |
| P2 | `training_area` | 23 categorias |
| T0 | `topic` | T01…Tn, ou `none` |
| T1–T4, G1–G3, S1–S2 | `T1`…`S2` | 1 a 5; "Não sei avaliar" e vazio → ausente, contados à parte |
| F1 | `comment` | texto |

**Na análise:**
- a coordenação é contada junto com os docentes, porque é um grupo pequeno;
- grupos com menos de 3 respostas não são mostrados.
