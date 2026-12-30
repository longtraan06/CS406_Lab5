"""Render report.md as an A4 PDF; install reportlab to use this optional tool."""
from html import escape
from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent
pdfmetrics.registerFont(TTFont('Arial', 'C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('ArialBold', 'C:/Windows/Fonts/arialbd.ttf'))
pdfmetrics.registerFontFamily('Arial', normal='Arial', bold='ArialBold', italic='Arial', boldItalic='ArialBold')
body = ParagraphStyle('body', fontName='Arial', fontSize=11, leading=16, spaceAfter=8, textColor=colors.HexColor('#263746'))
heading = ParagraphStyle('heading', parent=body, fontName='ArialBold', fontSize=13.5, leading=19, spaceBefore=11, spaceAfter=7, textColor=colors.HexColor('#17405e'), keepWithNext=True)
title = ParagraphStyle('title', parent=heading, fontSize=19, leading=26, alignment=TA_CENTER, spaceBefore=6, spaceAfter=10)


def formatted(s):
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', escape(s).replace('`', ''))


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor('#d9e5ec'))
    canvas.line(45, 43, A4[0] - 45, 43)
    canvas.setFont('Arial', 9)
    canvas.setFillColor(colors.grey)
    canvas.drawString(45, 28, 'CS406 | Trần Ngọc Long - 24521015')
    canvas.drawRightString(A4[0] - 45, 28, str(doc.page))
    canvas.restoreState()


def main():
    lines = (ROOT / 'report.md').read_text(encoding='utf-8').splitlines()
    story, i = [], 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line:
            continue
        if line == '---PAGE---':
            continue
        elif line.startswith('# '):
            story.append(Paragraph(formatted(line[2:]), title))
        elif line.startswith('## '):
            if line.startswith('## 9.'):
                story.append(PageBreak())
            story.append(Paragraph(formatted(line[3:]), heading))
        elif line.startswith('!['):
            match = re.match(r'!\[(.*?)\]\((.*?)\)', line)
            if not match:
                raise ValueError(line)
            image = Image(str(ROOT / match.group(2)))
            scale = min(440 / image.imageWidth, 320 / image.imageHeight)
            image.drawWidth, image.drawHeight = image.imageWidth * scale, image.imageHeight * scale
            story.append(KeepTogether([image, Paragraph(formatted(match.group(1)), ParagraphStyle('caption', parent=body, alignment=TA_CENTER, fontSize=9, leading=12))]))
        elif line.startswith('|'):
            rows = []
            while True:
                cells = [c.strip() for c in line.strip('|').split('|')]
                if not all(set(c) <= set('-: ') for c in cells):
                    rows.append([Paragraph(formatted(c), body) for c in cells])
                if i >= len(lines) or not lines[i].strip().startswith('|'):
                    break
                line = lines[i].strip()
                i += 1
            table = Table(rows, repeatRows=1, hAlign='LEFT')
            table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#deebf2')), ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f4f8fa')]), ('GRID', (0, 0), (-1, -1), .35, colors.HexColor('#c7d6df')), ('VALIGN', (0, 0), (-1, -1), 'TOP')]))
            story.append(KeepTogether([table, Spacer(1, 8)]))
        else:
            story.append(Paragraph(formatted(line), body))
    doc = SimpleDocTemplate(str(ROOT / 'report.pdf'), pagesize=A4, leftMargin=55, rightMargin=55, topMargin=48, bottomMargin=48, title='Báo cáo CS406 - Phát hiện khẩu trang')
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


if __name__ == '__main__':
    main()
