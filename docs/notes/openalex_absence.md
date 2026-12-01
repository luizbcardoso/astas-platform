# Note: periods without relevant OpenAlex records

Draft for the final paper's discussion (2026-11-29).

## The idea

Each work gets OpenAlex topics (topic, subfield, field, domain). For each topic and year, ASTAS counts the world works OpenAlex has in it. Sometimes a local work falls in a topic, or a combination of topics, with **no relevant OpenAlex works in that period**. That suggests the program may have worked on the theme before it appeared in indexed literature. It is an argument for the system, but an **indication, not proof** of being first.

## Why "it was the first" cannot be claimed

- **Coverage:** OpenAlex does not index everything; Portuguese-language literature, theses, regional journals and proceedings are under-represented. PPGNano itself is barely indexed: 20 UFN dissertations on 2026-11-18 (`astas-topicmodel/docs/06_openalex.md`).
- **Automatic classification:** a classifier assigns topics to local and world works alike; errors on either side create false absences.
- **Granularity:** with 4,516 topics, a new theme tends to fall into a broader, populated topic; absence shows up more in topic combinations or short periods.
- **Dates:** OpenAlex's year may be the indexed version's, not the first disclosure; the local date is the defence.
- **Absence of evidence is not evidence of absence.**

## How to measure and present

1. For each local topic, the OpenAlex topics of its works (classifier weights) and, per year, the world count in each.
2. A period counts as "without relevant records" when the world count is below a threshold. The threshold is tested at several values (sensitivity analysis), and a result is reported only if it does not hinge on one value.
3. The same at subfield level, to separate "new theme" from "rare theme".
4. On the dashboard the wording stays neutral ("Períodos com poucas publicações no mundo"), always with the coverage notice, never "first" or "pioneer".

## For the paper

Present it as an **exploratory capability**: the system points to candidates for early research, and an expert confirms or discards them (e.g. in the questionnaire or a literature review). Cite studies on OpenAlex coverage by language and document type, checked in E7-06 before entering the text.
