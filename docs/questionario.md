# Questionário (rascunho pronto para o Google Forms)

Data: 2026-12-01. Montado a partir de `03_metodo.md` (D64, D66) para a coleta logo depois do parecer do CEP.

**Base da coleta:** o sistema que já está no ar, https://astas.overclk.tech, com os 10 tópicos do Artigo 2 (NMF K=10). É a linha de base da dissertação, e o link não muda durante a coleta. A numeração 1 a 10 é a mesma das telas.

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

Texto: Abra **https://astas.overclk.tech** no celular ou no computador e explore por alguns minutos. Na busca, digite palavras da sua área de pesquisa (por exemplo, "curcumina" ou "nanotubos") e veja em quais tópicos ela aparece. Se você ainda não tem uma área definida, escolha uma que você conheça ou avalie o conjunto.

| Código | Pergunta | Tipo | Opções |
|---|---|---|---|
| T0 | Qual tópico mais se aproxima da sua área de pesquisa ou de uma área que você conhece? | Múltipla escolha, com "Ir para a seção com base na resposta" | Opções 1 a 10 → seção 3 · Última opção → seção 4 |

As opções de T0:
1. Tópico 1: Nanocarregadores para entrega de fármacos em modelos animais
2. Tópico 2: Entrega de fármaco por nanocápsulas para a pele
3. Tópico 3: Síntese e aplicações de nanotubos de carbono
4. Tópico 4: Nanomateriais para remoção de poluentes no tratamento de águas
5. Tópico 5: Interações entre grafeno e moléculas
6. Tópico 6: Desenvolvimento e avaliação de sistemas nanoestruturados com óleos essenciais
7. Tópico 7: Materiais nanocompósitos para aplicações médicas e de radiação
8. Tópico 8: Formulações nanoestruturadas para tratamento da inflamação e doenças
9. Tópico 9: Análise de expressão gênica e vias biológicas no câncer
10. Tópico 10: Desenvolvimento e caracterização de formulações lipossomais
11. Ainda não tenho área definida / prefiro avaliar o conjunto

Os rótulos são os que estão no ar em 2026-12-01. Se algum mudar antes da coleta, copie de novo da aba Tópicos.

## Seção 3. O tópico que você escolheu

| Código | Afirmação |
|---|---|
| T1 | O tópico representa bem essa área de pesquisa. |
| T2 | O nome do tópico descreve bem o tema. |
| T3 | Os trabalhos listados no tópico pertencem a ele. |
| T4 | A ligação do tópico com a literatura mundial (aba "Local e global") faz sentido. |

## Seção 4. O conjunto

| Código | Afirmação |
|---|---|
| G1 | Os tópicos, juntos, representam a produção do programa. |
| G2 | Não falta nenhum tema importante do programa. |
| G3 | O sistema ajuda a entender as linhas de pesquisa do programa. |

## Seção 5. ODS (adicional)

Só entra se os ODS estiverem visíveis no sistema no dia do envio. Se não estiverem, a seção sai.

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

- [ ] Colar o TCLE aprovado na seção 0.
- [ ] Conferir as ramificações: C0 "Não" encerra; T0 opção 11 pula para a seção 4.
- [ ] Decidir sobre a seção 5 (ODS).
- [ ] Preencher num celular real e num computador, e conferir que nenhuma pergunta precisa de rolagem para o lado.
- [ ] Enviar uma resposta de teste, baixar o CSV (Respostas → Mais → Baixar respostas (.csv)), conferir as colunas e apagar a resposta de teste.
- [ ] Colar o link do formulário no botão "Responder questionário" do sistema.

## Livro de códigos (para o painel, D66)

| Coluna do CSV (texto da pergunta) | Item | Valores |
|---|---|---|
| Carimbo de data/hora | `timestamp` | data |
| C0 | `consent` | Sim / Não |
| P1 | `role` | 6 categorias |
| P2 | `training_area` | 23 categorias |
| T0 | `topic` | 1 a 10, ou `none` |
| T1–T4, G1–G3, S1–S2 | `T1`…`S2` | 1 a 5; "Não sei avaliar" e vazio → ausente, contados à parte |
| F1 | `comment` | texto |

**Na análise:**
- a coordenação é contada junto com os docentes, porque é um grupo pequeno;
- grupos com menos de 3 respostas não são mostrados.
