#!/usr/bin/env python3
import os
import re
import sys
import urllib.request
from pathlib import Path
from fpdf import FPDF

FONT_DIR = Path("fonts")
FONT_DIR.mkdir(exist_ok=True)

FONT_FILES = {"": "DejaVuSans.ttf", "B": "DejaVuSans-Bold.ttf", "I": "DejaVuSans-Oblique.ttf"}
FONT_URLS = [
    "https://cdn.jsdelivr.net/gh/dejavu-fonts/dejavu-fonts@2.37/ttf/{name}",
    "https://github.com/dejavu-fonts/dejavu-fonts/raw/v2.37/ttf/{name}",
]
SYSTEM_FONTS = {
    "": ["C:\\Windows\\Fonts\\arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
    "B": ["C:\\Windows\\Fonts\\arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "I": ["C:\\Windows\\Fonts\\ariali.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"],
}

def find_font(style):
    target = FONT_DIR / FONT_FILES[style]
    if target.exists() and target.stat().st_size > 10000: return target
    for tmpl in FONT_URLS:
        try:
            urllib.request.urlretrieve(tmpl.format(name=FONT_FILES[style]), target)
            if target.exists() and target.stat().st_size > 10000: return target
        except Exception:
            if target.exists(): target.unlink()
    for path in SYSTEM_FONTS.get(style, []):
        if os.path.exists(path): return Path(path)
    return None

class CursPDF(FPDF):
    def __init__(self, fonts):
        super().__init__(format="A4")
        self.set_auto_page_break(auto=True, margin=20)
        self.add_font("DejaVu", "", str(fonts[""]))
        self.add_font("DejaVu", "B", str(fonts.get("B", fonts[""])))
        self.add_font("DejaVu", "I", str(fonts.get("I", fonts[""])))
        self.set_margins(20, 20, 20)

    def _reset_x(self): self.set_x(self.l_margin)

    def _safe_multi(self, h, text, fill=False, size=11, style="", color=(0, 0, 0)):
        # AQUI ESTÀ L'ARREGLO: Si no hi ha pàgina, en crea una
        if self.page_no() == 0:
            self.add_page()
            
        self.set_font("DejaVu", style, size)
        self.set_text_color(*color)
        self.set_x(self.l_margin + 0.01)
        try:
            self.multi_cell(0, h, text, fill=fill)
            return
        except Exception:
            pass
        try:
            self.set_font("DejaVu", style, size - 1)
            self.set_x(self.l_margin + 0.01)
            self.multi_cell(0, h, text, fill=fill)
            return
        except Exception:
            pass
        safe_text = "".join(c if ord(c) < 128 else "?" for c in text)
        self.set_font("DejaVu", style, size)
        self.set_x(self.l_margin + 0.01)
        self.multi_cell(0, h, safe_text, fill=fill)

    def header(self):
        if self.page_no() == 1: return
        x0, y0 = self.get_x(), self.get_y()
        self.set_font("DejaVu", "", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 5, "Curs: De zero a una app d'IA", align="R")
        self.set_xy(self.l_margin, y0 + 7)

    def footer(self):
        self.set_y(-15)
        self.set_font("DejaVu", "", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"- {self.page_no()} -", align="C")
        self._reset_x()

    def h1(self, text):
        self.add_page()
        self._reset_x()
        self.set_font("DejaVu", "B", 24)
        self.set_text_color(20, 20, 90)
        try: self.multi_cell(0, 12, text)
        except: self.multi_cell(0, 12, "".join(c if ord(c) < 128 else "?" for c in text))
        self.ln(4)
        self.set_draw_color(20, 20, 90)
        y = self.get_y()
        self.line(20, y, 190, y)
        self.ln(6)
        self._reset_x()

    def h2(self, text):
        # AQUI ESTÀ L'ARREGLO
        if self.page_no() == 0: self.add_page()
        if self.get_y() > 240: self.add_page()
        self.ln(3)
        self._safe_multi(8, text, size=16, style="B", color=(30, 30, 110))
        self.ln(2)

    def h3(self, text):
        # AQUI ESTÀ L'ARREGLO
        if self.page_no() == 0: self.add_page()
        if self.get_y() > 255: self.add_page()
        self._safe_multi(7, text, size=13, style="B", color=(60, 60, 130))
        self.ln(1)

    def para(self, text):
        self._safe_multi(6, text, size=11)
        self.ln(2)

    def code(self, text):
        # AQUI ESTÀ L'ARREGLO
        if self.page_no() == 0: self.add_page()
        self.set_fill_color(245, 245, 245)
        self.set_text_color(20, 20, 20)
        self.set_font("DejaVu", "", 9)
        text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
        lines = text.replace("\r", "").split("\n")
        for line in lines:
            self.set_x(self.l_margin)
            self.multi_cell(0, 5, "  " + line, fill=True)
        self.ln(2)

    def table(self, rows):
        if not rows: return
        # AQUI ESTÀ L'ARREGLO
        if self.page_no() == 0: self.add_page()
        
        rows = [r.strip() for r in rows if r.strip()]
        rows = [r for r in rows if not re.match(r"^\|?[\s\-:|]+\|?$", r)]
        if not rows: return

        parsed = []
        for r in rows:
            if r.startswith('|'): r = r[1:]
            if r.endswith('|'): r = r[:-1]
            parsed.append([c.strip() for c in r.split('|')])

        if not parsed: return
        num_cols = len(parsed[0])
        col_widths = [0] * num_cols
        for row in parsed:
            for i, cell in enumerate(row):
                if i < num_cols: col_widths[i] = max(col_widths[i], len(cell))

        available_width = self.w - self.l_margin - self.r_margin
        total_chars = sum(col_widths) + num_cols * 2
        if total_chars == 0: return
        
        final_widths = [(w + 2) * available_width / total_chars for w in col_widths]
        final_widths[-1] += available_width - sum(final_widths)

        self._reset_x()
        self.set_font("DejaVu", "B", 8)
        self.set_fill_color(240, 240, 240)
        for i, cell in enumerate(parsed[0]):
            if i < num_cols: self.cell(final_widths[i], 7, " " + cell, border=1, fill=True)
        self.ln()

        self.set_font("DejaVu", "", 8)
        self.set_text_color(0, 0, 0)
        for row in parsed[1:]:
            self.set_x(self.l_margin)
            for i, cell in enumerate(row):
                if i < num_cols: self.cell(final_widths[i], 6, " " + cell, border=1)
            self.ln()
        self.ln(2)

    def bullet(self, text, level=0):
        # AQUI ESTÀ L'ARREGLO
        if self.page_no() == 0: self.add_page()
        self.set_x(self.l_margin + 5 + level * 5)
        self.set_font("DejaVu", "", 11)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 6, "• " + text)

    def numbered(self, num, text):
        # AQUI ESTÀ L'ARREGLO
        if self.page_no() == 0: self.add_page()
        self.set_x(self.l_margin + 5)
        self.set_font("DejaVu", "", 11)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 6, f"{num}. " + text)

    def callout(self, text):
        self.set_fill_color(255, 250, 230)
        self._safe_multi(5.5, "  " + text, fill=True, size=10, color=(80, 60, 20))

def clean_inline(text):
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    return text

def render_markdown(pdf, md):
    lines = md.split("\n")
    i = 0
    in_code = False
    code_buf, para_buf, table_buf = [], [], []

    def flush_para():
        nonlocal para_buf
        if para_buf:
            pdf.para(clean_inline(" ".join(para_buf)))
            para_buf = []

    def flush_table():
        nonlocal table_buf
        if table_buf:
            pdf.table(table_buf)
            table_buf = []

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Detectar blocs de codi en una sola línia (ex: ```bash mkdir a cd b ```)
        m = re.match(r"^```(\w*)\s*(.*?)\s*```$", stripped)
        if m:
            flush_para(); flush_table()
            pdf.code(m.group(2))
            i += 1
            continue

        if in_code:
            if stripped.startswith("```"):
                pdf.code("\n".join(code_buf))
                code_buf = []
                in_code = False
            else:
                code_buf.append(line)
            i += 1
            continue

        if stripped.startswith("```"):
            flush_para(); flush_table()
            in_code = True
            i += 1
            continue

        if stripped.startswith("|"):
            flush_para()
            table_buf.append(stripped)
            i += 1
            continue
        else:
            flush_table()

        if stripped.startswith("# "):
            flush_para(); pdf.h1(clean_inline(stripped[2:]))
        elif stripped.startswith("## "):
            flush_para(); pdf.h2(clean_inline(stripped[3:]))
        elif stripped.startswith("### "):
            flush_para(); pdf.h3(clean_inline(stripped[4:]))
        elif re.match(r"^[-*] ", stripped):
            flush_para()
            pdf.bullet(clean_inline(stripped[2:]))
        elif re.match(r"^\d+\. ", stripped):
            flush_para()
            m = re.match(r"^(\d+)\. (.+)", stripped)
            pdf.numbered(m.group(1), clean_inline(m.group(2)))
        elif stripped.startswith("> "):
            flush_para()
            pdf.callout(clean_inline(stripped[2:]))
        elif stripped == "":
            flush_para()
        else:
            para_buf.append(stripped)
        i += 1

    flush_para()
    flush_table()
    if in_code: pdf.code("\n".join(code_buf))

def main():
    if len(sys.argv) < 2:
        print("Ús: python md_a_pdf.py entrada.md [sortida.pdf]")
        sys.exit(1)
    entrada = Path(sys.argv[1])
    sortida = Path(sys.argv[2]) if len(sys.argv) > 2 else entrada.with_suffix(".pdf")
    if not entrada.exists():
        print(f"Error: no existeix {entrada}")
        sys.exit(1)

    print("Buscant fonts...")
    fonts = {s: find_font(s) for s in FONT_FILES}
    if not fonts[""]:
        print("ERROR: no s'ha pogut obtenir cap font.")
        sys.exit(1)

    pdf = CursPDF(fonts)
    render_markdown(pdf, entrada.read_text(encoding="utf-8"))
    pdf.output(str(sortida))
    print(f"\n✓ PDF generat: {sortida.resolve()}")

if __name__ == "__main__":
    main()