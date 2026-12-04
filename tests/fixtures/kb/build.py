"""
Builds the evaluation knowledge base from the Markdown / text sources in src/, in every supported format,
so the benchmark also exercises the DOCX, PDF and HTML extractors:

    DOCX  iis-web-server-runbook, employee-onboarding, sql-server-operations   (Word heading / list styles, a table)
    PDF   network-outage-escalation, security-incident-response, it-team-contacts  (font-size headings, bookmarks,
          table rows and a key-value form, extracted like a real registration form)
    HTML  backup-and-restore-policy, patch-management-policy, remote-desktop-support  (with nav / footer / script noise)
    TXT   *.txt as is,  MD  the rest as is

    python tests/fixtures/kb/build.py <out_dir>

Needs python-docx and fpdf2 (fpdf2 is only used here, for the test fixtures).
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

SRC = Path(__file__).parent / "src"
DOCX = {"iis-web-server-runbook", "employee-onboarding", "sql-server-operations"}
PDF = {"network-outage-escalation", "security-incident-response", "it-team-contacts"}
HTML = {"backup-and-restore-policy", "patch-management-policy", "remote-desktop-support"}


def md_blocks(text: str):
    """Tiny Markdown reader for the fixture sources: (kind, payload)."""
    out, para, items, table = [], [], [], []

    def flush():
        if para:
            out.append(("p", " ".join(para))); para.clear()
        if items:
            out.append(("ol" if items[0][0] else "ul", [t for _, t in items])); items.clear()
        if table:
            out.append(("table", list(table))); table.clear()

    for line in text.splitlines():
        s = line.strip()
        if not s:
            flush(); continue
        m = re.match(r"^(#{1,6})\s+(.*)", s)
        if m:
            flush(); out.append((f"h{len(m.group(1))}", m.group(2))); continue
        if s.startswith("|"):
            if para or items:
                flush()
            if not re.fullmatch(r"\|[\s:|-]+\|?", s):
                table.append([c.strip() for c in s.strip("|").split("|")])
            continue
        m = re.match(r"^(\d+)\.\s+(.*)", s)
        if m:
            if para or table:
                flush()
            items.append((True, m.group(2))); continue
        m = re.match(r"^[-*]\s+(.*)", s)
        if m:
            if para or table:
                flush()
            items.append((False, m.group(1))); continue
        if items:
            flush()
        para.append(s)
    flush()
    return out


def runs(text: str):
    """Split inline `code` spans: [(text, is_code)]."""
    parts = re.split(r"(`[^`]+`)", text)
    return [(p[1:-1], True) if p.startswith("`") else (p, False) for p in parts if p]


def to_docx(src: Path, dest: Path) -> None:
    import docx
    from docx.shared import Pt

    d = docx.Document()
    blocks = md_blocks(src.read_text(encoding="utf-8"))
    d.core_properties.title = next((b[1] for b in blocks if b[0] == "h1"), src.stem)
    for kind, payload in blocks:
        if kind == "h1":
            d.add_heading(payload, level=0)              # "Title" style
        elif kind[0] == "h":
            d.add_heading(payload, level=int(kind[1]) - 1)
        elif kind in ("ol", "ul"):
            for t in payload:
                p = d.add_paragraph(style="List Number" if kind == "ol" else "List Bullet")
                for txt, code in runs(t):
                    r = p.add_run(txt)
                    if code:
                        r.font.name = "Consolas"; r.font.size = Pt(9.5)
        elif kind == "table":
            tbl = d.add_table(rows=len(payload), cols=len(payload[0]))
            tbl.style = "Table Grid"
            for i, row in enumerate(payload):
                for j, cell in enumerate(row[:len(payload[0])]):
                    tbl.cell(i, j).text = re.sub(r"`", "", cell)
        else:
            p = d.add_paragraph()
            for txt, code in runs(payload):
                r = p.add_run(txt)
                if code:
                    r.font.name = "Consolas"; r.font.size = Pt(9.5)
    d.save(str(dest))


def latin(s: str) -> str:
    rep = {"—": "-", "–": "-", "’": "'", "‘": "'", "“": '"', "”": '"', "›": ">",
           "→": "->", "…": "..."}
    for a, b in rep.items():
        s = s.replace(a, b)
    return s.encode("latin-1", "replace").decode("latin-1")


def to_pdf(src: Path, dest: Path) -> None:
    from fpdf import FPDF

    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(True, margin=18)
    pdf.add_page()
    blocks = md_blocks(src.read_text(encoding="utf-8"))
    pdf.set_title(latin(next((b[1] for b in blocks if b[0] == "h1"), src.stem)))
    w = pdf.w - pdf.l_margin - pdf.r_margin
    for kind, payload in blocks:
        if kind[0] == "h":
            lv = int(kind[1])
            size = {1: 20, 2: 14, 3: 12}.get(lv, 12)
            pdf.ln(3)
            pdf.start_section(latin(payload), level=lv - 1)
            pdf.set_font("Helvetica", "B", size)
            pdf.multi_cell(w, size * 0.5, latin(payload), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)
        elif kind in ("ol", "ul"):
            pdf.set_font("Helvetica", "", 10.5)
            for i, t in enumerate(payload, 1):
                bullet = f"{i}. " if kind == "ol" else "- "
                pdf.multi_cell(w, 5.2, latin(bullet + t.replace("`", "")), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1.5)
        elif kind == "table":
            pdf.set_font("Helvetica", "", 10)
            cw = w / len(payload[0])
            for row in payload:
                for cell in row[:len(payload[0])]:
                    pdf.cell(cw, 6, latin(cell.replace("`", ""))[:60], border=1)
                pdf.ln(6)
            pdf.ln(2)
        else:
            pdf.set_font("Helvetica", "", 10.5)
            pdf.multi_cell(w, 5.2, latin(payload.replace("`", "")), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)
    pdf.output(str(dest))


def to_html(src: Path, dest: Path) -> None:
    import html as H

    def inline(t):
        return "".join(f"<code>{H.escape(x)}</code>" if c else H.escape(x) for x, c in runs(t))

    blocks = md_blocks(src.read_text(encoding="utf-8"))
    title = next((b[1] for b in blocks if b[0] == "h1"), src.stem)
    body = []
    for kind, payload in blocks:
        if kind[0] == "h":
            body.append(f"<{kind}>{inline(payload)}</{kind}>")
        elif kind in ("ol", "ul"):
            body.append(f"<{kind}>" + "".join(f"<li>{inline(t)}</li>" for t in payload) + f"</{kind}>")
        elif kind == "table":
            rows = "".join("<tr>" + "".join(f"<{'th' if i == 0 else 'td'}>{inline(c)}</{'th' if i == 0 else 'td'}>"
                                            for c in r) + "</tr>" for i, r in enumerate(payload))
            body.append(f"<table>{rows}</table>")
        else:
            body.append(f"<p>{inline(payload)}</p>")
    page = f"""<!doctype html><html><head><meta charset="utf-8"><title>{H.escape(title)} - IT Wiki</title>
<style>body{{font-family:sans-serif}}</style><script>window.analytics = {{track: function(){{}}}};</script></head>
<body><nav><a href="/">Home</a> | <a href="/policies">Policies</a> | <a href="/search">Search the wiki</a></nav>
<main><article>{''.join(body)}</article></main>
<footer><p>IT Wiki - internal use only. Page owner: IT Operations. Report a problem with this page.</p></footer>
</body></html>"""
    dest.write_text(page, encoding="utf-8")


def build(out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    made = []
    for src in sorted(SRC.iterdir()):
        stem = src.stem
        if stem in DOCX:
            dest = out / f"{stem}.docx"; to_docx(src, dest)
        elif stem in PDF:
            dest = out / f"{stem}.pdf"; to_pdf(src, dest)
        elif stem in HTML:
            dest = out / f"{stem}.html"; to_html(src, dest)
        else:
            dest = out / src.name; shutil.copyfile(src, dest)
        made.append(dest)
    return made


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "out"
    for p in build(target):
        print(p)
