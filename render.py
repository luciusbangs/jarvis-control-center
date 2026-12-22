from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Preformatted, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import html, re, textwrap
ROOT=Path(__file__).parent
OUT=ROOT.parent
for name,file in [('DV','DejaVuSans.ttf'),('DV-Bold','DejaVuSans-Bold.ttf'),('DV-Mono','DejaVuSansMono.ttf'),('DV-Italic','DejaVuSans-Oblique.ttf')]:
    pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
pdfmetrics.registerFontFamily('DV',normal='DV',bold='DV-Bold',italic='DV-Italic',boldItalic='DV-Bold')
NAVY=colors.HexColor('#101b2e'); AMBER=colors.HexColor('#b96612'); TEAL=colors.HexColor('#007e7b'); LIGHT=colors.HexColor('#eef4f7')
styles={
'body':ParagraphStyle('body',fontName='DV',fontSize=10.1,leading=14.5,spaceAfter=8,textColor=NAVY),
'title':ParagraphStyle('title',fontName='DV-Bold',fontSize=32,leading=38,spaceAfter=18,textColor=colors.HexColor('#a85608')),
'subtitle':ParagraphStyle('subtitle',fontName='DV-Bold',fontSize=22,leading=28,spaceAfter=20,textColor=NAVY),
'heading':ParagraphStyle('heading',fontName='DV-Bold',fontSize=21,leading=26,spaceAfter=14,textColor=TEAL),
'h3':ParagraphStyle('h3',fontName='DV-Bold',fontSize=12.5,leading=16,spaceAfter=10,textColor=NAVY),
'bullet':ParagraphStyle('bullet',fontName='DV',fontSize=10.1,leading=14.5,leftIndent=13,firstLineIndent=-10,spaceAfter=6,textColor=NAVY),
'table':ParagraphStyle('table',fontName='DV',fontSize=9.0,leading=12.3,textColor=NAVY),
'tablehead':ParagraphStyle('tablehead',fontName='DV-Bold',fontSize=9.0,leading=12.3,textColor=colors.white),
'code':ParagraphStyle('code',fontName='DV-Mono',fontSize=8.2,leading=11,spaceAfter=11,backColor=LIGHT,borderPadding=8,textColor=NAVY),
}
def fmt(s):
    s=html.escape(s,quote=False)
    s=re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)',r'<link href="\2" color="#007e7b"><u>\1</u></link>',s)
    s=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',s)
    s=re.sub(r'`([^`]+)`',r'<font name="DV-Mono" size="9">\1</font>',s)
    return s
def para(s,sty='body'):return Paragraph(fmt(s),styles[sty])
text=(ROOT/'README.md').read_text()
parts=text.split('<!-- PAGE -->')
story=[]
for i,part in enumerate(parts):
    if i:story.append(PageBreak())
    if not i:story.append(Spacer(1,80))
    lines=part.strip().splitlines();j=0
    while j<len(lines):
        line=lines[j].strip()
        if not line:j+=1;continue
        if line.startswith('```'):
            j+=1; code=[]
            while j<len(lines) and not lines[j].strip().startswith('```'):
                code.extend(textwrap.wrap(lines[j],width=91,replace_whitespace=False,drop_whitespace=False,break_long_words=True) or ['']);j+=1
            story.append(Preformatted('\n'.join(code),styles['code']));j+=1;continue
        if line.startswith('|'):
            rows=[]
            while j<len(lines) and lines[j].strip().startswith('|'):
                arr=[x.strip() for x in lines[j].strip().strip('|').split('|')]
                if not all(re.fullmatch(r'[:\- ]+',x) for x in arr):
                    rows.append(arr)
                j+=1
            n=len(rows[0]);w=492; widths=[w*.27,w*.73] if n==2 else [w*.24,w*.42,w*.34]
            parsed=[[para(x,'tablehead' if a==0 else 'table') for x in b] for a,b in enumerate(rows)]
            t=Table(parsed,colWidths=widths,repeatRows=1,hAlign='LEFT'); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,LIGHT]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,0),.6,TEAL)]))
            story.extend([t,Spacer(1,12)]);continue
        if line.startswith('# '):story.append(para(line[2:],'title'))
        elif line.startswith('## '):story.append(para(line[3:],'subtitle' if not i else 'heading'))
        elif line.startswith('### '):story.append(para(line[4:],'h3'))
        elif re.match(r'^(- |[0-9]+\. )',line):
            story.append(para(('• '+line[2:]) if line.startswith('- ') else line,'bullet'))
        else:
            chunks=[line];j+=1
            while j<len(lines) and lines[j].strip() and not re.match(r'^(#|\||```|- |[0-9]+\. )',lines[j].strip()):
                chunks.append(lines[j].strip());j+=1
            story.append(para(' '.join(chunks)));continue
        j+=1
def adorn(c,doc):
    w,h=letter;c.setFillColor(NAVY);c.rect(0,h-29,w,29,fill=1,stroke=0)
    c.setFillColor(colors.HexColor('#ffbd60'));c.setFont('DV-Bold',8);c.drawString(60,h-18,'BUILT FROM AN IPHONE  /  CONTROL CENTER')
    c.setFillColor(TEAL);c.setStrokeColor(colors.HexColor('#d9e4e7'));c.line(60,39,w-60,39)
    c.setFont('DV',8);c.drawString(60,24,'FIELD GUIDE  •  DECEMBER 2026');c.drawRightString(w-60,24,str(doc.page))
doc=SimpleDocTemplate(str(OUT/'Built-from-an-iPhone-Control-Center.pdf'),pagesize=letter,rightMargin=60,leftMargin=60,topMargin=60,bottomMargin=56,title='Built from an iPhone: The JARVIS Control Center',author='Independent project')
doc.build(story,onFirstPage=adorn,onLaterPages=adorn)
