"""E4-03: 30 works of PPGNano, stratified by catalogue group, in one HTML page to check the sections by eye.

Each section shows its pages, method, status and its first and last 300 characters, with links to the PDF page.
The marks (OK / Erro and a note) stay in the browser and are exported as CSV. The page holds thesis text, so it is
written to `data/` (outside git). Run with `make sections-sample`.
"""
import html
import json
import random
from collections import defaultdict
from pathlib import Path

from sqlalchemy import select

from core.db.models import Paper, PaperFile, PaperSection, Program
from core.db.session import get_sessionmaker
from core.log import log_event

OUTPUT = Path("data/e4_03_sample.html")
SIZE = 30
PER_GROUP = 2
SEED = 4303
EDGE = 300
ORDER = ("resumo", "abstract", "introduction", "objectives", "methods", "results", "articles", "conclusion",
         "references")
GROUPS = {
    "partial_only": "Só versão parcial (embargo)",
    "two_versions": "Duas versões não parciais",
    "pypdf": "Páginas lidas pelo pypdf",
    "ocr_needed": "Páginas só com imagem",
    "outline": "Seções pelo outline do PDF",
    "pattern": "Seções por padrão de título",
    "articles": "Tese por artigos",
    "english": "Trabalho em inglês",
    "review": "Seção fora da faixa ou ausente",
    "toc": "Normal: sumário impresso",
}


def groups_of(paper: Paper, chosen: PaperFile, found: dict[str, PaperSection]) -> list[str]:
    counts = (chosen.page_sources or {}).get("counts", {})
    introduction = found.get("introduction")
    method = introduction.method if introduction else None
    marks = {
        "partial_only": paper.text_status == "partial_only",
        "two_versions": chosen.choice_reason == "most_complete_non_partial",
        "pypdf": counts.get("pypdf", 0) > 0,
        "ocr_needed": counts.get("ocr_needed", 0) > 0,
        "outline": method == "outline",
        "pattern": method == "pattern",
        "articles": "articles" in found,
        "english": (paper.language or "").lower().startswith("en")
                   or bool(introduction and "INTRODUCTION" in (introduction.title or "").upper()),
        "review": any(kind not in found or found[kind].status != "found" for kind in ("introduction", "conclusion")),
    }
    return [group for group, hit in marks.items() if hit] or ["toc"]


def stratified(works: list[dict], size: int) -> list[dict]:
    """Up to PER_GROUP works of each group, rarest group first, then the normal group fills the rest."""
    rng = random.Random(SEED)  # noqa: S311 - a reproducible sample, not security
    by_group: dict[str, list[dict]] = defaultdict(list)
    for work in works:
        for group in work["groups"]:
            by_group[group].append(work)
    picked: list[dict] = []
    for group in sorted(GROUPS, key=lambda g: (g == "toc", len(by_group[g]))):
        pool = [work for work in by_group[group] if work not in picked]
        rng.shuffle(pool)
        quota = size - len(picked) if group == "toc" else PER_GROUP
        picked += pool[:max(0, min(quota, size - len(picked)))]
    return sorted(picked, key=lambda work: int(work["handle"].rsplit("/", 1)[-1]))


def load() -> list[dict]:
    session = get_sessionmaker()()
    rows = session.execute(
        select(Paper, PaperFile).join(Program, Program.id == Paper.program_id)
        .join(PaperFile, (PaperFile.paper_id == Paper.id) & PaperFile.is_chosen)
        .where(Program.process_enabled).order_by(Paper.id)).all()
    sections: dict[int, dict[str, PaperSection]] = defaultdict(dict)
    for section in session.scalars(select(PaperSection)):
        sections[section.paper_id][section.kind] = section
    works = []
    for paper, chosen in rows:
        found = sections[paper.id]
        works.append({
            "handle": paper.handle, "title": paper.title, "url": paper.source_url, "groups": groups_of(paper, chosen,
                                                                                                         found),
            "file": chosen.original_name, "pdf_url": chosen.source_url, "local": f"../media/{chosen.path}",
            "reason": chosen.choice_reason, "pages": chosen.page_count, "readers": chosen.page_sources.get("counts"),
            "sections": [{"kind": kind, "title": s.title, "first": s.first_page, "last": s.last_page,
                          "method": s.method, "status": s.status, "chars": s.char_count, "text": s.text or ""}
                         for kind in ORDER if (s := found.get(kind))],
            "missing": [kind for kind in ("resumo", "abstract", "introduction", "conclusion") if kind not in found],
        })
    session.close()
    return works


def thousands(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def edge_text(text: str, start: bool) -> str:
    piece = text[:EDGE] if start else text[-EDGE:]
    return html.escape(piece if len(text) > EDGE or start else "")


def card(work: dict) -> str:
    rows = []
    for s in work["sections"]:
        key = f"{work['handle']}|{s['kind']}"
        link = f"{html.escape(work['local'])}#page={s['first']}"
        rows.append(f"""
        <tr data-key="{html.escape(key)}">
          <th scope="row">{s['kind']}<small>{html.escape(s['title'] or '')}</small></th>
          <td><a href="{link}" target="_blank" rel="noopener">p. {s['first']}–{s['last']}</a>
              <small>{s['method']} · {s['status']} · {thousands(s['chars'])} car.</small></td>
          <td><p class="edge">{edge_text(s['text'], True)}</p>
              <p class="edge end">… {edge_text(s['text'], False)}</p></td>
          <td class="mark">
            <label><input type="radio" name="{html.escape(key)}" value="ok"> OK</label>
            <label><input type="radio" name="{html.escape(key)}" value="erro"> Erro</label>
            <input type="text" aria-label="Nota sobre {s['kind']}" placeholder="nota">
          </td>
        </tr>""")
    missing = f"<p class='missing'>Sem: {', '.join(work['missing'])}</p>" if work["missing"] else ""
    groups = "".join(f"<span class='chip'>{GROUPS[g]}</span>" for g in work["groups"])
    readers = ", ".join(f"{k} {v}" for k, v in (work["readers"] or {}).items())
    return f"""
    <article>
      <header>
        <h2><a href="{html.escape(work['url'] or '')}" target="_blank" rel="noopener">{work['handle']}</a>
            {html.escape(work['title'])}</h2>
        <p>{groups}</p>
        <p class="meta">{html.escape(work['file'])} · {work['reason']} · {work['pages']} p. ({readers}) ·
           <a href="{html.escape(work['local'])}" target="_blank" rel="noopener">PDF local</a> ·
           <a href="{html.escape(work['pdf_url'] or '')}" target="_blank" rel="noopener">PDF no TEDE</a></p>
        {missing}
      </header>
      <table><thead><tr><th>Seção</th><th>Páginas</th><th>Início … fim</th><th>Avaliação</th></tr></thead>
      <tbody>{''.join(rows)}</tbody></table>
    </article>"""


STYLE = """
:root { color-scheme: light dark; --ink: #1d2433; --muted: #5b6478; --line: #d9dee8; --bg: #f7f8fb; --card: #fff;
        --accent: #1f5fae; }
@media (prefers-color-scheme: dark) { :root { --ink: #e6e9f0; --muted: #9aa3b5; --line: #2c3342; --bg: #12161f;
        --card: #1a1f2b; --accent: #7fb0ec; } }
body { margin: 0; padding: 24px max(16px, 4vw); font: 15px/1.5 system-ui, sans-serif; color: var(--ink);
       background: var(--bg); }
h1 { font-size: 1.4rem; margin: 0 0 4px; } h2 { font-size: 1.05rem; margin: 0 0 6px; }
a { color: var(--accent); } small { display: block; color: var(--muted); font-size: .8rem; }
.summary, article { background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 16px;
                    margin-bottom: 16px; }
.chip { display: inline-block; font-size: .75rem; border: 1px solid var(--line); border-radius: 999px;
        padding: 1px 8px; margin: 0 4px 4px 0; }
.meta, .missing { color: var(--muted); font-size: .85rem; margin: 4px 0; } .missing { color: #b54708; }
table { width: 100%; border-collapse: collapse; } th, td { text-align: left; vertical-align: top;
        border-top: 1px solid var(--line); padding: 8px 6px; }
.edge { margin: 0 0 4px; font-size: .85rem; white-space: pre-wrap; max-width: 70ch; }
.end { color: var(--muted); } .mark label { display: block; } .mark input[type=text] { width: 100%; }
tr.ok { background: color-mix(in srgb, #1a7f37 10%, transparent); }
tr.erro { background: color-mix(in srgb, #cf222e 12%, transparent); }
.bar { position: sticky; top: 0; background: var(--bg); padding: 8px 0; display: flex; gap: 12px;
       align-items: center; z-index: 1; }
button { font: inherit; padding: 6px 12px; min-height: 44px; }
@media (max-width: 700px) { table, thead, tbody, tr, th, td { display: block; } thead { display: none; } }
"""

SCRIPT = """
const KEY = "e4-03-marks";
const marks = JSON.parse(localStorage.getItem(KEY) || "{}");
const rows = [...document.querySelectorAll("tr[data-key]")];
function paint(row) { const m = marks[row.dataset.key] || {}; row.className = m.verdict || ""; }
function count() {
  const done = rows.filter((r) => (marks[r.dataset.key] || {}).verdict).length;
  const errors = rows.filter((r) => (marks[r.dataset.key] || {}).verdict === "erro").length;
  document.getElementById("progress").textContent = `${done} de ${rows.length} seções avaliadas, ${errors} com erro`;
}
for (const row of rows) {
  const m = marks[row.dataset.key] || {};
  for (const radio of row.querySelectorAll("input[type=radio]")) {
    radio.checked = radio.value === m.verdict;
    radio.addEventListener("change", () => { marks[row.dataset.key] = { ...m, ...marks[row.dataset.key],
      verdict: radio.value }; localStorage.setItem(KEY, JSON.stringify(marks)); paint(row); count(); });
  }
  const note = row.querySelector("input[type=text]");
  note.value = m.note || "";
  note.addEventListener("input", () => { marks[row.dataset.key] = { ...marks[row.dataset.key], note: note.value };
    localStorage.setItem(KEY, JSON.stringify(marks)); });
  paint(row);
}
count();
document.getElementById("export").addEventListener("click", () => {
  const quote = (v) => `"${String(v ?? "").replaceAll('"', '""')}"`;
  const lines = [["handle", "section", "verdict", "note"].join(",")];
  for (const row of rows) { const [h, s] = row.dataset.key.split("|"); const m = marks[row.dataset.key] || {};
    lines.push([h, s, m.verdict, m.note].map(quote).join(",")); }
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([lines.join("\\n")], { type: "text/csv" }));
  link.download = "e4_03_avaliacao.csv"; link.click();
});
"""


def page(sample: list[dict], works: list[dict]) -> str:
    counts = {group: sum(1 for w in sample if group in w["groups"]) for group in GROUPS}
    available = {group: sum(1 for w in works if group in w["groups"]) for group in GROUPS}
    summary = "".join(f"<tr><td>{label}</td><td>{counts[g]}</td><td>{available[g]}</td></tr>"
                      for g, label in GROUPS.items())
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>E4-03 amostra de seções</title><style>{STYLE}</style></head><body>
<h1>E4-03: 30 trabalhos para conferir as seções</h1>
<p class="meta">Confira se cada seção começa e termina no lugar certo (início e fim mostrados; o link abre o PDF na
página). Marque OK ou Erro, anote o que estiver errado e exporte o CSV no fim. As marcações ficam salvas neste
navegador. Amostra estratificada por grupo do catálogo, semente {SEED}, de {len(works)} trabalhos.</p>
<section class="summary"><table><thead><tr><th>Grupo</th><th>Na amostra</th><th>No corpus</th></tr></thead>
<tbody>{summary}</tbody></table></section>
<div class="bar"><span id="progress"></span><button id="export" type="button">Exportar CSV</button></div>
{''.join(card(work) for work in sample)}
<script>{SCRIPT}</script></body></html>"""


def main() -> None:
    works = load()
    sample = stratified(works, SIZE)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(page(sample, works), encoding="utf-8")
    groups = {group: sum(1 for w in sample if group in w["groups"]) for group in GROUPS}
    log_event("sections.sample", {"works": len(works), "sample": len(sample), "groups": groups},
              handles=json.dumps([w["handle"] for w in sample]))


if __name__ == "__main__":
    main()
