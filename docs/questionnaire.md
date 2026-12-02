# Questionnaire

Single source of the question texts (D64, D66, D74–D76). The form is in Portuguese, so the texts below are exact Portuguese strings; `config/questionnaire.yaml` repeats them to read the CSV. `03_method.md` holds the method.

## What the agent needs to know

1. There is a **Google Forms** questionnaire; Luiz pastes its link in the admin (FR-D09).
2. Answers come out as a **CSV** (Respostas → Mais → Baixar respostas (.csv)).
3. The agent builds **one admin page** that reads this CSV and produces **charts and a simple report** for the qualitative evaluation, **printable to PDF from the browser**, Portuguese by default with English available (last section of this file).
4. **Test:** Luiz and the supervisor answer the form; the agent adds random answers in a temporary file outside the repository, produces the report, Luiz reviews it, and the file is deleted (D60). Neither the mock data nor its generator enter git.
5. **The questions are the current draft.** Luiz may change them with the agent; a change touches only this file and `config/questionnaire.yaml`, never the code.

**Base:** the PPGNano dashboard (`/dashboard/ppgnano`) with the frozen version (T01…Tn) and SDGs; the link sent to participants points straight to it.

**Flow:** Luiz and the supervisor test form and dashboard → their feedback goes to Claude for the final version → the form is sent only after CEP approval.

**Two entry paths, same form (starting with consent):**
- From the form link: the description, before consent, asks to open the dashboard **in another tab** (leaving Forms on a phone can reload it and lose answers).
- From the dashboard: the "Avaliar os tópicos (5 min)" invite (`04_interface.md`).

**About 5 minutes.** Every question is a choice (scale or list) with branching; only the last one is free text, optional (D76).

**Form settings:**
- do not collect e-mail; do not limit to one response (it would require login);
- only consent is required;
- each statement is a separate **Múltipla escolha** question, not a grid (a 6-column grid scrolls sideways on phones; [guide](https://www.pipiform.com/blog/google-forms-multiple-choice-grid-iphone/));
- text marked *Ajuda* goes in the question's description field, not the title (the CSV uses the title only);
- once collection opens, **do not edit question texts**: reading the CSV depends on them;
- Portuguese only.

**Scale of every statement**, always in this order: Discordo totalmente · Discordo · Nem concordo nem discordo · Concordo · Concordo totalmente · Não sei avaliar / não vi. The last option stays apart from the neutral point ([Krosnick et al., 2002](https://doi.org/10.1086/341394)).

## Form

**Título:** Avaliação do ASTAS: tópicos de pesquisa do PPGNano

**Descrição:** Esta pesquisa avalia se o ASTAS, um sistema que organiza automaticamente as teses e dissertações do PPGNano em tópicos, representa bem as áreas de pesquisa do programa. Responder leva cerca de 5 minutos, depois de olhar o sistema. Não pedimos nome nem e-mail, e todas as perguntas, exceto o consentimento, são opcionais.

**Antes de responder, abra o ASTAS em outra aba: https://astas.overclk.tech/dashboard/ppgnano.** Use a busca com palavras da sua área (por exemplo, "curcumina" ou "nanotubos") e depois volte a esta aba.

### Section 0. Consentimento

Text: *(paste the CEP-approved TCLE)*

| Code | Question | Type | Options |
|---|---|---|---|
| C0 | Li o termo e concordo em participar | Multiple choice, required | Sim, concordo → section 1 · Não concordo → submit |

### Section 1. Sobre você

| Code | Question | Type | Options |
|---|---|---|---|
| P1 | Qual é a sua relação com o PPGNano? *(Ajuda: se tiver mais de uma, escolha a principal.)* | Multiple choice | Discente de mestrado · Discente de doutorado · Egresso(a) · Docente do programa · Docente de outro programa ou instituição · Coordenação ou gestão · Outra relação |
| P2 | Qual é a sua área de formação? *(Ajuda: a da sua graduação principal.)* | Dropdown | Biomedicina · Bioquímica · Ciência da Computação · Ciências Biológicas · Ciências da Saúde e da Vida · Ciências Farmacêuticas · Enfermagem · Engenharias · Farmacologia · Farmácia · Física · Física Médica · Fisioterapia · Matemática · Medicina · Nanociências · Nutrição · Odontologia · Psicologia · Química · Radiologia · Sistemas de Informação · Outra (áreas afins) |

Areas come from the program's admission notice (`config/training_areas.yaml`); the report groups them into 5 large areas so no one is identifiable.

### Section 2. Sua área no sistema

Text: Se ainda não explorou o sistema, abra o link da descrição em outra aba antes de continuar. Use a busca com palavras da sua área de pesquisa e veja em quais tópicos ela aparece. Se você ainda não tem uma área definida, escolha uma que você conheça ou avalie o conjunto.

| Code | Question | Type | Options |
|---|---|---|---|
| TOP0 | Qual tópico mais se aproxima da sua área de pesquisa ou de uma área que você conhece? *(Ajuda: o código, T01, T02…, aparece em cada tópico do sistema.)* | Multiple choice with "Ir para a seção com base na resposta" | Topics → section 3 · last option → section 4 |

Options: the frozen topics as "T01: rótulo", copied from the Tópicos page on freeze day, plus "Ainda não tenho área definida / prefiro avaliar o conjunto".

**Skipped TOP0:** an unanswered optional question follows the section's "Após a seção 2" setting, which by default is the next section. Set "Após a seção 2" to **section 4** and send each topic option to section 3 explicitly, so whoever skips TOP0 never rates a topic.

### Section 3. O tópico que você escolheu

| Code | Statement |
|---|---|
| TOP1 | Este tópico representa bem a área de pesquisa que você escolheu. |
| TOP2 | O nome do tópico descreve bem o tema. |
| TOP3 | A maioria dos trabalhos que vi neste tópico combina com ele. |
| TOP4 | Os temas da literatura mundial ligados a este tópico (bloco "Este tópico no mundo", na página do tópico) combinam com ele. |

### Section 4. Agora pense em todos os tópicos juntos

| Code | Statement |
|---|---|
| ALL1 | Juntos, os tópicos representam bem o que se pesquisa no programa. |
| ALL2 | Os tópicos cobrem os temas importantes do programa. |
| ALL3 | Os tópicos ajudam a entender do que trata a pesquisa do programa. |

### Section 5. Objetivos de Desenvolvimento Sustentável (ODS)

Text: Os ODS aparecem como etiquetas coloridas na página de cada trabalho. Abra 2 ou 3 trabalhos para ver as etiquetas. Se você não abriu nenhum trabalho, marque "Não sei avaliar / não vi" ou pule esta seção.

| Code | Statement |
|---|---|
| ODS1 | Nos trabalhos que abri, os ODS marcados combinam com o assunto do trabalho. |
| ODS2 | Ver os ODS ajuda a entender como o programa contribui para o desenvolvimento sustentável. |

### Section 6. Comentário

| Code | Question | Type |
|---|---|---|
| F1 | Quer comentar algo? Sugestões, temas que faltaram ou o que achou dos tópicos. | Paragraph, optional |

**Confirmation message:** Obrigado pela participação! Suas respostas não pedem identificação e serão analisadas apenas em conjunto.

## Before sending

- [ ] Paste the CEP-approved TCLE.
- [ ] Copy the frozen T01…Tn labels into TOP0.
- [ ] Check branching: C0 "Não" submits; TOP0's topics go to section 3, its last option to section 4; "Após a seção 2" set to section 4 (skipping TOP0 jumps to section 4).
- [ ] Luiz and the supervisor test on a real phone (including opening from WhatsApp) and a computer; no question scrolls sideways; feedback to Claude.
- [ ] Send a test answer, download the CSV, check the columns against `config/questionnaire.yaml`, delete the test answer.
- [ ] Paste the form link in the admin (FR-D09) so the invites appear.

## Codebook (`config/questionnaire.yaml`, D66)

| Question | Code | Values |
|---|---|---|
| Carimbo de data/hora | `timestamp` | date |
| C0 | `consent` | rows without "Sim, concordo" are counted in the summary and excluded from **all** analysis |
| P1 | `role` | 7 categories |
| P2 | `training_area` | 23 categories, grouped into 5 in the report |
| TOP0 | `TOP0` | T01…Tn or `none`; when empty or `none`, TOP1–TOP4 are treated as missing |
| TOP1–TOP4, ALL1–ALL3, ODS1–ODS2 | same codes | 1–5; "Não sei avaliar / não vi" and empty counted apart |
| F1 | `comment` | text |

## Admin questionnaire page (FR-A16, D74)

**Input:** the admin uploads the Forms CSV; it is read in memory, never stored in the database or on disk (upload again to see it again). Reading follows `config/questionnaire.yaml`: columns matched by exact question text; scale labels mapped to 1–5; "não sei / não vi" and empty counted apart; an unknown column or value gives a readable error with expected and received side by side. The English report uses the codebook's display-only `text_en`, `scale_en` and `values_en`, never translations made at run time.

**Report header:** collection period (first and last answer), evaluated published version, codebook date, total answers, and "Respostas sem consentimento foram excluídas de toda a análise".

**Content, top to bottom:**
1. **Summary:** totals; counts by role and by large training area (Bar List with written numbers); how many chose each topic and how many rated only the whole.
2. **Per statement**, grouped by section: diverging stacked bars centred on neutral ([Heiberger and Robbins, 2014](https://doi.org/10.18637/jss.v057.i05)); a separate grey bar for "não sei / não vi" and blank; written counts ("3 de 5 (60%)") and n per bar; a table with n, median, IQR, % agree + strongly agree, "não sei / não vi" and response rate (section 3 is answered only by those who chose a topic).
3. **Per topic:** a compact table of TOP1–TOP4, one row per chosen topic.
4. **Per profile:** section 4 bars by role and by large area.
5. **Link with the metrics** (of the frozen version participants saw): only if ≥ 5 topics have ≥ 3 ratings; side-by-side table (human median and each topic metric) and Spearman with n and the note "exploratório, sem teste de significância".
6. **Comments (F1):** plain text (external content, never rendered as HTML); grouped by topic only when the group has ≥ 3 answers, otherwise one list.

**Anonymity:** no cell, cut or crossing with fewer than 3 answers (shows "menos de 3"); "Coordenação ou gestão" merged into "Docente do programa"; 23 training areas → 5 large areas; comments go into the PDF only if "Incluir comentários no PDF" is on, after the warning "Revise os comentários: retire nomes ou detalhes que identifiquem alguém."

**Other rules:** numbers always written, nothing on hover; charts from FUSE or the library FUSE uses inside; Portuguese by default, English available.

**Export:** "Imprimir / salvar em PDF" calls `window.print()`; the `@media print` sheet hides navigation, uses A4, forces the light theme and keeps colours (`color-scheme: light`, `print-color-adjust: exact`), avoids splitting charts (`break-inside: avoid`), repeats the report header, has no animation.

**Tests (E11-02):** a small hand-made CSV with known values checks medians, percentages, the "não sei" count, the exclusion of non-consenting rows, the unknown-column error and the fewer-than-3 rule on cells and crossings.

**Limits (for the report and the dissertation):** duplicates cannot be detected without login; all statements are positive (possible acquiescence bias, mitigated by concrete wording); respondents have already seen what they rate.
