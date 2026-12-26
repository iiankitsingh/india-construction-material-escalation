"""Render the research working paper to five professionally laid-out pages."""
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
import re,html
root=Path(__file__).resolve().parent
fonts=Path('/usr/share/fonts/truetype/dejavu')
pdfmetrics.registerFont(TTFont("DVS",str(fonts/'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont("DVSB",str(fonts/'DejaVuSans-Bold.ttf')))
pdfmetrics.registerFont(TTFont("DVR",str(fonts/'DejaVuSerif.ttf')))
navy=colors.HexColor('#16344b');teal=colors.HexColor('#146d75');muted=colors.HexColor('#506070')
style={
 "title":ParagraphStyle('title',fontName='DVSB',fontSize=24,leading=29,textColor=navy,spaceAfter=12),
 "sub":ParagraphStyle('sub',fontName='DVS',fontSize=12,leading=15,textColor=teal,spaceAfter=14),
 "meta":ParagraphStyle('meta',fontName='DVS',fontSize=9.5,leading=14,textColor=muted,spaceAfter=16),
 "head":ParagraphStyle('head',fontName='DVSB',fontSize=14,leading=18,textColor=navy,spaceAfter=8,spaceBefore=9),
 "body":ParagraphStyle('body',fontName='DVR',fontSize=10.4,leading=15.7,textColor=colors.HexColor('#202933'),spaceAfter=9),
 "caption":ParagraphStyle('caption',fontName='DVS',fontSize=8.5,leading=12,textColor=muted,spaceAfter=7),
 "cell":ParagraphStyle('cell',fontName='DVS',fontSize=8.2,leading=11,textColor=navy),
 "em":ParagraphStyle('em',fontName='DVSB',fontSize=9.3,leading=13,textColor=teal,spaceAfter=6),
}
def para(x,k='body'):
    s=html.escape(x).replace('**','')
    s=re.sub(r'∑','sum',s)
    return Paragraph(s,style[k])
def tbl(rows,widths):
    ts=[[para(str(c),'cell') for c in row] for row in rows]
    t=Table(ts,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#cde5e6')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f0f5f6')]),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LINEBELOW',(0,0),(-1,0),.6,teal)]))
    return t

text=(root/'paper/PAPER.md').read_text()
parts=re.split(r'^### ',text,flags=re.M)
sections={}
for part in parts[1:]:
 heading,*body=part.strip().split('\n',1);sections[heading]=body[0].strip() if body else ''
def paras(s):
    return [para(x.strip()) for x in s.split('\n\n') if x.strip()]
def split_table(s):
    lines=s.splitlines();start=next(i for i,x in enumerate(lines) if x.startswith('|'))
    end=start
    while end<len(lines) and lines[end].startswith('|'):end+=1
    rows=[[u.strip() for u in x.strip('|').split('|')] for x in lines[start:end] if not re.fullmatch(r'[|:\-\s]+',x)]
    return '\n'.join(lines[:start]).strip(),rows,'\n'.join(lines[end:]).strip()
def head(s):return para(s,'head')
story=[para('WORKING PAPER  /  CONSTRUCTION ECONOMICS','em'),Spacer(1,12),para("Beyond Headline Inflation: Construction-Material Escalation Risk in India",'title'),para("An empirical audit of official wholesale price indices, April 2022–March 2026",'sub'),para("Ankit Singh | Independent research portfolio | 27 December 2026",'meta'),para("Technical working paper. Prepared with automated development assistance; not peer reviewed, no agency affiliation.",'caption'),head("Abstract"),*paras(sections['Abstract']),head("1. Introduction"),*paras(sections['1. Introduction']),PageBreak()]
a,b,c=split_table(sections['2. Data, provenance and method'])
story.extend([para('Keywords: India; construction inputs; wholesale price index; material procurement; cost escalation; real estate','caption'),head('2. Data, provenance and method'),*paras(a),tbl(b,[225,80,80,80]),Spacer(1,8),*paras(c),PageBreak()])
p=sections['3. Results'];st,tab,rest=split_table(p)
above,second,after=split_table(rest)
# Separate material paragraph and figure marker from table 2 caption.
pars=[x.strip() for x in above.split('\n\n') if x.strip() and not x.startswith('![')]
story.extend([head('3. Results'),para('Table 1. Full-period change, April 2022–March 2026 (old base)','caption'),tbl(tab,[350,115]),Spacer(1,7),para(pars[0]),Image(str(root/'results/material_escalation.png'),width=465,height=337),para('Figure 1. Sources: OEA WPI series published in RBI Bulletin; all indices rebased to April 2022 in panel A. Panel B shows matched 12-month material-basket gaps. March 2026 is provisional.','caption'),PageBreak(),head('3. Results (continued)'),para('Table 2. Material basket minus headline WPI (percentage points)','caption'),tbl(second,[91,52,50,67,67,67,71]),Spacer(1,10),*paras(after),head('4. Implications for construction procurement'),*paras(sections['4. Implications for construction procurement']),PageBreak(),head('5. Limitations and future research'),*paras(sections['5. Limitations and future research']),head('6. Reproducibility'),*paras(sections['6. Reproducibility']),head('References')])
for x in sections['References'].splitlines():
 if x.strip(): story.append(para(x.strip(),'caption'))
def footer(c,doc):
    W,H=A4;c.setStrokeColor(teal);c.line(42,H-38,W-42,H-38)
    c.setFont('DVS',8);c.setFillColor(muted);c.drawString(42,H-30,'INDIA CONSTRUCTION MATERIAL PRICE RISK  |  RESEARCH WORKING PAPER')
    c.line(42,35,W-42,35);c.drawString(42,23,'Historical WPI analysis  /  December 2026');c.drawRightString(W-42,23,str(doc.page))
doc=SimpleDocTemplate(str(root/'paper/india-construction-material-escalation.pdf'),pagesize=A4,rightMargin=65,leftMargin=65,topMargin=53,bottomMargin=50,title='Beyond Headline Inflation: Construction-Material Escalation Risk in India',author='Ankit Singh | Independent research portfolio')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
