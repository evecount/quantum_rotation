import re, html, os, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('DVS','/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'))
pdfmetrics.registerFont(TTFont('DVS-B','/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'))
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DV-B','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
pdfmetrics.registerFontFamily('DVS',normal='DVS',bold='DVS-B',italic='DVS',boldItalic='DVS-B')
src=open(os.path.join(os.path.dirname(__file__),'manuscript.md')).read()
def inl(s):
 s=s.replace('&nbsp;',' ')
 s=html.escape(s)
 s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
 s=re.sub(r'(?<!\*)\*([^*\n]+)\*(?!\*)',r'<i>\1</i>',s)
 s=re.sub(r'`([^`]+)`',r'\1',s)
 return s
S={
 'title':ParagraphStyle('t',fontName='DVS-B',fontSize=17,leading=22,alignment=TA_CENTER,spaceAfter=12),
 'h2':ParagraphStyle('h2',fontName='DV-B',fontSize=13,leading=16,spaceBefore=14,spaceAfter=6),
 'h3':ParagraphStyle('h3',fontName='DV-B',fontSize=11.5,leading=14,spaceBefore=10,spaceAfter=4),
 'p':ParagraphStyle('p',fontName='DVS',fontSize=10.5,leading=15,alignment=TA_JUSTIFY,spaceAfter=7),
 'c':ParagraphStyle('c',fontName='DVS',fontSize=10.5,leading=14,alignment=TA_CENTER,spaceAfter=3),
 'q':ParagraphStyle('q',fontName='DVS',fontSize=9.8,leading=13.5,leftIndent=12,rightIndent=12,spaceAfter=7,textColor=colors.HexColor('#222222')),
 'li':ParagraphStyle('li',parent=ParagraphStyle('x',fontName='DVS',fontSize=10.5,leading=15),leftIndent=16,firstLineIndent=0,bulletIndent=6,spaceAfter=5,alignment=TA_JUSTIFY),
 'cell':ParagraphStyle('cell',fontName='DV',fontSize=8.3,leading=10.5),
 'cellb':ParagraphStyle('cellb',fontName='DV-B',fontSize=8.3,leading=10.5),
}
lines=src.splitlines(); story=[]; i=0; first=True
while i<len(lines):
 l=lines[i].rstrip()
 if not l.strip(): i+=1; continue
 if l.startswith('|'):
  rows=[]
  while i<len(lines) and lines[i].startswith('|'):
   cells=[c.strip() for c in lines[i].strip().strip('|').split('|')]
   if not all(re.fullmatch(r':?-{2,}:?',c) for c in cells): rows.append(cells)
   i+=1
  data=[[Paragraph(inl(c),S['cellb'] if r==0 else S['cell']) for c in row] for r,row in enumerate(rows)]
  w=170*mm; n=len(rows[0])
  widths=[w*0.34]+[w*0.66/(n-1)]*(n-1) if n>3 else [w*0.5]+[w*0.5/(n-1)]*(n-1)
  t=Table(data,colWidths=widths,repeatRows=1); t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.4,colors.grey),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#eeeeee')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
  story += [Spacer(1,4),t,Spacer(1,8)]; continue
 if l.startswith('# '): story.append(Paragraph(inl(l[2:]),S['title']))
 elif l.startswith('## '): story.append(Paragraph(inl(l[3:]),S['h2']))
 elif l.startswith('### '): story.append(Paragraph(inl(l[4:]),S['h3']))
 elif l.startswith('> '):
  buf=[l[2:]]
  while i+1<len(lines) and lines[i+1].startswith('> '): i+=1; buf.append(lines[i][2:])
  story.append(Paragraph(inl(' '.join(buf)),S['q']))
 elif re.match(r'^- ',l): story.append(Paragraph(inl(l[2:]),S['li'],bulletText='•'))
 elif re.match(r'^\d+\. ',l):
  m=re.match(r'^(\d+)\. (.*)',l); story.append(Paragraph(inl(m.group(2)),S['li'],bulletText=m.group(1)+'.'))
 else:
  # front matter centered until Abstract
  style=S['c'] if len(story)<6 and not l.startswith('We describe') else S['p']
  story.append(Paragraph(inl(l),style))
 i+=1
out=os.path.join(os.path.dirname(__file__),'q-rotate.pdf')
def foot(c,d):
 c.saveState(); c.setFont('DV',8); c.drawCentredString(A4[0]/2,12*mm,str(d.page)); c.restoreState()
SimpleDocTemplate(out,pagesize=A4,leftMargin=20*mm,rightMargin=20*mm,topMargin=18*mm,bottomMargin=18*mm,title='Coordinate-Free Blind Parity with Lie-Algebraic Rotation: A Simulation Benchmark of a SWAP-Test Pose-Search Protocol',author='Gwendalynn Lim and Benjamin Lim').build(story,onFirstPage=foot,onLaterPages=foot)
print(out, os.path.getsize(out))
