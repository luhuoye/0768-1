from pathlib import Path
from html import escape

def save_novel(path, content):
    p=Path(path); ext=p.suffix.lower()
    if ext in ('.txt','.md'):
        p.write_text(content,encoding='utf-8-sig' if ext=='.txt' else 'utf-8')
    elif ext=='.html':
        p.write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>小说</title><body><pre style="white-space:pre-wrap">'+escape(content)+'</pre></body></html>',encoding='utf-8')
    elif ext=='.docx':
        from docx import Document
        d=Document()
        for line in content.splitlines(): d.add_paragraph(line)
        d.save(str(p))
    elif ext=='.pdf':
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.pagesizes import A4
        pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
        style=ParagraphStyle('Chinese',fontName='STSong-Light',fontSize=12,leading=20,wordWrap='CJK')
        story=[]
        for line in content.splitlines():
            if line.strip(): story.append(Paragraph(escape(line),style))
            else: story.append(Spacer(1,12))
        SimpleDocTemplate(str(p),pagesize=A4).build(story)
    else: raise ValueError('不支持的格式，请选择 TXT、MD、DOCX、HTML 或 PDF。')
