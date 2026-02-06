"""
Script to convert the Value Proposition Markdown file into a formatted Word document.
"""
import re
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

INPUT_MD = r"c:\code\value proposition - SDLC\Value_Proposition_SDLC_GitHub_Copilot_Adoption.md"
OUTPUT_DOCX = r"c:\code\value proposition - SDLC\Value_Proposition_SDLC_GitHub_Copilot_Adoption.docx"


def set_cell_shading(cell, color_hex):
    """Set background color for a table cell."""
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), color_hex)
    shading.set(qn('w:val'), 'clear')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_borders(cell, color="999999", size="4"):
    """Set borders on a cell."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        element = OxmlElement(f'w:{edge}')
        element.set(qn('w:val'), 'single')
        element.set(qn('w:sz'), size)
        element.set(qn('w:space'), '0')
        element.set(qn('w:color'), color)
        tcBorders.append(element)
    tcPr.append(tcBorders)


def clean_text(text):
    """Remove markdown formatting artifacts."""
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # bold
    text = re.sub(r'\*(.*?)\*', r'\1', text)  # italic
    text = re.sub(r'`(.*?)`', r'\1', text)  # code
    text = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text)  # links — keep text
    text = text.replace('\\u2014', '—').replace('\\u2192', '→')
    # Remove emoji
    text = re.sub(r'[⚡🧪🔍📚🛡️🚀✅🤖📊🔗⏱️📈🔐💰🏗️👥📋🎯💡📉]', '', text)
    return text.strip()


def add_formatted_run(paragraph, text):
    """Parse markdown bold/italic and add formatted runs."""
    # Split by bold markers
    parts = re.split(r'(\*\*.*?\*\*)', text)
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        else:
            # Handle italic within non-bold parts
            sub_parts = re.split(r'(\*.*?\*)', part)
            for sub in sub_parts:
                if sub.startswith('*') and sub.endswith('*') and not sub.startswith('**'):
                    run = paragraph.add_run(sub[1:-1])
                    run.italic = True
                else:
                    # Handle links
                    link_parts = re.split(r'\[(.*?)\]\(.*?\)', sub)
                    for lp in link_parts:
                        if lp:
                            paragraph.add_run(lp)


def parse_table(lines):
    """Parse markdown table lines into list of rows (list of cells)."""
    rows = []
    for line in lines:
        line = line.strip()
        if line.startswith('|') and not re.match(r'^\|[\s\-\|]+\|$', line):
            cells = [c.strip() for c in line.split('|')[1:-1]]
            rows.append(cells)
    return rows


def add_table_to_doc(doc, rows):
    """Add a formatted table to the document."""
    if not rows:
        return
    num_cols = len(rows[0])
    table = doc.add_table(rows=len(rows), cols=num_cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

    for i, row_data in enumerate(rows):
        row = table.rows[i]
        for j, cell_text in enumerate(row_data):
            if j < len(row.cells):
                cell = row.cells[j]
                cell.text = ''
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)

                clean = clean_text(cell_text)
                if i == 0:
                    # Header row
                    run = p.add_run(clean)
                    run.bold = True
                    run.font.size = Pt(9)
                    run.font.color.rgb = RGBColor(255, 255, 255)
                    set_cell_shading(cell, "1F4E79")
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                else:
                    run = p.add_run(clean)
                    run.font.size = Pt(9)
                    if i % 2 == 0:
                        set_cell_shading(cell, "E8F0FE")
                set_cell_borders(cell)

    doc.add_paragraph()  # spacing after table


def main():
    with open(INPUT_MD, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.split('\n')

    doc = Document()

    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)

    # Heading styles
    for level in range(1, 5):
        heading_style = doc.styles[f'Heading {level}']
        heading_style.font.name = 'Calibri'
        heading_style.font.color.rgb = RGBColor(31, 78, 121)

    # Title
    title = doc.add_heading('Value Proposition: Adopting a Modern SDLC with GitHub & GitHub Copilot', level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.color.rgb = RGBColor(31, 78, 121)
        run.font.size = Pt(22)

    # Subtitle info
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run('Date: February 6, 2026  |  Version: 1.3')
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(100, 100, 100)

    doc.add_paragraph()  # spacing

    i = 0
    table_buffer = []
    in_table = False
    in_blockquote = False
    in_small = False  # Track <small> blocks for smaller font

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Skip title lines (already added)
        if stripped.startswith('# Value Proposition:') or stripped in ('**Date:** February 6, 2026', '**Version:** 1.0', '**Version:** 1.1', '**Version:** 1.2', '**Version:** 1.3', '---'):
            i += 1
            continue

        # Skip <small> and </small> HTML tags but track state
        if stripped == '<small>':
            in_small = True
            i += 1
            continue
        if stripped == '</small>':
            in_small = False
            i += 1
            continue

        # Handle tables
        if stripped.startswith('|'):
            if not in_table:
                in_table = True
                table_buffer = []
            table_buffer.append(stripped)
            i += 1
            continue
        elif in_table:
            # End of table
            rows = parse_table(table_buffer)
            add_table_to_doc(doc, rows)
            in_table = False
            table_buffer = []
            # Don't increment i, process current line

        # Headings
        if stripped.startswith('## '):
            heading_text = clean_text(stripped[3:])
            doc.add_heading(heading_text, level=1)
            i += 1
            continue
        elif stripped.startswith('### '):
            heading_text = clean_text(stripped[4:])
            doc.add_heading(heading_text, level=2)
            i += 1
            continue
        elif stripped.startswith('#### '):
            heading_text = clean_text(stripped[5:])
            doc.add_heading(heading_text, level=3)
            i += 1
            continue

        # Blockquotes
        if stripped.startswith('> '):
            quote_text = stripped[2:]
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(1.5)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(4)
            add_formatted_run(p, quote_text)
            font_size = Pt(8) if in_small else None
            for run in p.runs:
                run.font.italic = True
                run.font.color.rgb = RGBColor(80, 80, 80)
                if font_size:
                    run.font.size = font_size
            i += 1
            continue

        # Bullet points
        if stripped.startswith('- '):
            bullet_text = stripped[2:]
            p = doc.add_paragraph(style='List Bullet')
            add_formatted_run(p, bullet_text)
            if in_small:
                for run in p.runs:
                    run.font.size = Pt(8)
                    run.font.color.rgb = RGBColor(100, 100, 100)
            i += 1
            continue

        # Numbered list
        num_match = re.match(r'^(\d+)\.\s+(.*)', stripped)
        if num_match:
            p = doc.add_paragraph(style='List Number')
            add_formatted_run(p, num_match.group(2))
            if in_small:
                for run in p.runs:
                    run.font.size = Pt(8)
                    run.font.color.rgb = RGBColor(100, 100, 100)
            i += 1
            continue

        # Regular paragraph
        if stripped:
            # Check if this is a footnote line (e.g., "[1] https://...")
            is_footnote = re.match(r'^\[\d+\]\s+https?://', stripped)
            is_section_footnote_header = stripped.startswith('**Section') and 'Footnotes' in stripped
            p = doc.add_paragraph()
            if in_small or is_footnote:
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                add_formatted_run(p, stripped)
                for run in p.runs:
                    run.font.size = Pt(7.5)
                    run.font.color.rgb = RGBColor(100, 100, 100)
            elif is_section_footnote_header:
                add_formatted_run(p, stripped)
                for run in p.runs:
                    run.font.size = Pt(8)
                    run.font.color.rgb = RGBColor(80, 80, 80)
            else:
                add_formatted_run(p, stripped)
            i += 1
            continue

        i += 1

    # Handle any remaining table
    if in_table and table_buffer:
        rows = parse_table(table_buffer)
        add_table_to_doc(doc, rows)

    # Footer
    doc.add_paragraph()
    footer = doc.add_paragraph()
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run(
        'This document is confidential and intended for internal executive review. '
        'Distribution outside the approval committee requires authorization.'
    )
    run.font.size = Pt(9)
    run.font.italic = True
    run.font.color.rgb = RGBColor(128, 128, 128)

    doc.save(OUTPUT_DOCX)
    print(f"Word document generated successfully: {OUTPUT_DOCX}")


if __name__ == '__main__':
    main()
