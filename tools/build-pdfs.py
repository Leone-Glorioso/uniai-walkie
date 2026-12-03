import json,sys,os,re
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.platypus import BaseDocTemplate,PageTemplate,Frame,Paragraph,Spacer,PageBreak,Table,TableStyle,KeepTogether,Image as LogoImage
from reportlab.platypus.tableofcontents import TableOfContents
from pypdf import PdfReader

data=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'));out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
font=next((p for p in [os.environ.get('MANUAL_FONT',''),'C:/Windows/Fonts/arial.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/System/Library/Fonts/Supplemental/Arial.ttf'] if p and Path(p).exists()),None)
bold=next((p for p in [os.environ.get('MANUAL_FONT_BOLD',''),'C:/Windows/Fonts/arialbd.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/System/Library/Fonts/Supplemental/Arial Bold.ttf'] if p and Path(p).exists()),None)
if not font or not bold:raise RuntimeError('A Unicode TrueType regular/bold font is required')
pdfmetrics.registerFont(TTFont('UniAI',font));pdfmetrics.registerFont(TTFont('UniAI-Bold',bold));pdfmetrics.registerFontFamily('UniAI',normal='UniAI',bold='UniAI-Bold',italic='UniAI',boldItalic='UniAI-Bold')
PURPLE=colors.HexColor('#6333b4');INK=colors.HexColor('#242033');MUTED=colors.HexColor('#5e576e');SOFT=colors.HexColor('#f0ebf8');W,H=A4
styles={
 'body':ParagraphStyle('Body',fontName='UniAI',fontSize=10.4,leading=14.9,spaceAfter=8,textColor=INK),
 'intro':ParagraphStyle('Intro',fontName='UniAI',fontSize=11,leading=16,spaceAfter=12,textColor=MUTED),
 'step':ParagraphStyle('Step',fontName='UniAI',fontSize=10.4,leading=14.9,leftIndent=18,firstLineIndent=-18,spaceAfter=8,textColor=INK),
 'title':ParagraphStyle('Title',fontName='UniAI-Bold',fontSize=29,leading=34,spaceAfter=22,textColor=INK),
 'chapter':ParagraphStyle('Chapter',fontName='UniAI-Bold',fontSize=20,leading=25,spaceBefore=16,spaceAfter=14,textColor=PURPLE,keepWithNext=True),
 'task':ParagraphStyle('Task',fontName='UniAI-Bold',fontSize=15,leading=19,spaceBefore=15,spaceAfter=9,textColor=INK,keepWithNext=True),
 'small':ParagraphStyle('Small',fontName='UniAI',fontSize=8.5,leading=12,spaceAfter=8,textColor=MUTED),
 'toc0':ParagraphStyle('Toc0',fontName='UniAI-Bold',fontSize=11,leading=16,leftIndent=0,rightIndent=28,firstLineIndent=0,spaceBefore=9,textColor=PURPLE),
 'toc1':ParagraphStyle('Toc1',fontName='UniAI',fontSize=9.4,leading=14,leftIndent=12,rightIndent=28,firstLineIndent=0,spaceBefore=4,textColor=INK)
}
labels={'en':{'contents':'Contents','expected':'Expected result','note':'Important detail','edition':'Guide edition','intro':'Step-by-step navigation, actions, expected results and troubleshooting. Use the contents or the PDF bookmarks to jump to a task.','open':'Open the HTML handbook','responsibility':'Permissions follow the current signed-in role. This handbook does not grant access.','page':'Page','setup':'Installation and first sign-in guide'},'el':{'contents':'Περιεχόμενα','expected':'Αναμενόμενο αποτέλεσμα','note':'Σημαντική λεπτομέρεια','edition':'Έκδοση οδηγού','intro':'Αναλυτική πλοήγηση, ενέργειες, αποτελέσματα και αντιμετώπιση προβλημάτων. Χρησιμοποιήστε τα περιεχόμενα ή τους σελιδοδείκτες PDF για μετάβαση.','open':'Άνοιγμα οδηγού HTML','responsibility':'Τα δικαιώματα ακολουθούν τον τρέχοντα ρόλο. Ο οδηγός δεν παρέχει πρόσβαση.','page':'Σελίδα','setup':'Οδηγός εγκατάστασης και πρώτης σύνδεσης'}}
def clean(s):return re.sub(r'[\u2010-\u2015]','-',s)
def p(s,kind='body'):return Paragraph(escape(clean(s)),styles[kind])
def link(label,url):return Paragraph('<link href="'+escape(url)+'" color="#6333b4">'+escape(label)+'</link>',styles['body'])
class Book(BaseDocTemplate):
 def __init__(self,file,title,lang):
  super().__init__(str(file),pagesize=A4,leftMargin=48,rightMargin=48,topMargin=60,bottomMargin=50,title=title,author='UniAI',subject='UniAI Walkie '+data['version']+' handbook',creator='UniAI documentation build')
  self.book_title=title;self.lang=lang
  self.addPageTemplates(PageTemplate(id='manual',frames=[Frame(48,50,W-96,H-110,id='body',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)],onPage=self.decorate))
 def decorate(self,c,doc):
  c.saveState()
  if doc.page>1:
   c.setStrokeColor(colors.HexColor('#d9d2e7'));c.line(48,H-40,W-48,H-40);c.setFont('UniAI-Bold',8);c.setFillColor(PURPLE);c.drawString(48,H-30,'UniAI Walkie')
   title=clean(self.book_title)
   while pdfmetrics.stringWidth(title,'UniAI',7.4)>W-190:title=title[:-2]
   c.setFont('UniAI',7.4);c.setFillColor(MUTED);c.drawRightString(W-48,H-30,title)
  c.setFillColor(MUTED);c.setFont('UniAI',8);c.drawString(48,30,data['version']+' | '+data['edition']);c.drawRightString(W-48,30,labels[self.lang]['page']+' '+str(doc.page));c.restoreState()
 def afterFlowable(self,f):
  if hasattr(f,'toc_key'):
   key=f.toc_key;self.canv.bookmarkPage(key);self.canv.addOutlineEntry(clean(f.toc_title),key,f.toc_level,False);self.notify('TOCEntry',(f.toc_level,escape(clean(f.toc_title)),self.page,key))
def heading(title,key,level):
 f=p(title,'chapter' if level==0 else 'task');f.toc_key=key;f.toc_title=title;f.toc_level=level;return f
def box(title,s):
 t=Table([[Paragraph('<b>'+escape(title)+'</b><br/>'+escape(clean(s)),styles['body'])]],colWidths=[W-96]);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),SOFT),('BOX',(0,0),(-1,-1),.5,colors.HexColor('#ded5ed')),('LEFTPADDING',(0,0),(-1,-1),10),('RIGHTPADDING',(0,0),(-1,-1),10),('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),3)]));return t
def build(role,title,selected,lang,file,private=False):
 l=labels[lang];logo=Path(sys.argv[1]).parent/'assets/uniai-mark.png';brand=[LogoImage(str(logo),width=54,height=54,hAlign='LEFT'),Spacer(1,10)]if logo.exists()else[];story=[Spacer(1,20),*brand,p('UNIAI WALKIE','chapter'),Spacer(1,12),p(title,'title'),p(l['intro'],'intro'),Spacer(1,10),box(l['edition'],data['edition']+' | App '+data['version']),Spacer(1,18),p(l['responsibility']),link(l['open'],data['origin']+'/dl/'+('setup-'+lang+'.html' if role=='setup' else 'manual-'+role+'-'+lang+'.html')),link('Download / Εγκατάσταση',data['origin']+'/dl/')]
 if private:story+=[Spacer(1,12),box('PRIVATE - NOT FOR THE PUBLIC REPOSITORY','Contains internal operational references. No credentials or private keys are included.')]
 story+=[PageBreak(),p(l['contents'],'chapter')];toc=TableOfContents();toc.levelStyles=[styles['toc0'],styles['toc1']];toc.dotsMinLevel=0;story+=[toc,PageBreak()]
 last=None
 for a in selected:
  if a['cat']!=last:
   if last is not None:story.append(PageBreak())
   cat=data['categories'].get(a['cat'],{'en':'Private operations','el':'Ιδιωτική λειτουργία'})[lang];story.append(heading(cat,'cat-'+a['cat'],0));last=a['cat']
  story.extend([heading(a['title'][lang],a['id'],1),p(a['intro'][lang],'intro')])
  for i,s in enumerate(a['steps'][lang],1):story.append(p(str(i)+'. '+s,'step'))
  story.extend([box(l['expected'],a['result'][lang]),Spacer(1,7)])
  if a['note'][lang]:story.extend([p(l['note']+': '+a['note'][lang],'small'),Spacer(1,7)])
 book=Book(file,title,lang);book.multiBuild(story,maxPasses=12)
 reader=PdfReader(str(file));assert reader.outline,'missing bookmarks';assert len(reader.pages)>2
 text='\n'.join(pg.extract_text()or'' for pg in reader.pages);assert l['contents'] in text;assert all(a['title'][lang] in text.replace('\n',' ') for a in selected),'missing section';assert '\ufffd' not in text
 return {'file':file.name,'pages':len(reader.pages),'sections':len(selected),'bookmarks':True,'language':lang,'private':private}
rows=[]
if len(sys.argv)>3:
 private=json.loads(Path(sys.argv[3]).read_text(encoding='utf-8'))
 for lang in ['en','el']:rows.append(build('owner',private['title'][lang],private['articles'],lang,out/('UniAI-PRIVATE-owner-'+lang+'-'+data['version']+'.pdf'),private=True))
else:
 for lang in ['en','el']:
  for role,r in data['roles'].items():rows.append(build(role,r[lang],[a for a in data['articles'] if a['cat'] in r['cats']],lang,out/('uniai-'+role+'-'+lang+'-'+data['version']+'.pdf')))
  rows.append(build('setup',labels[lang]['setup'],[a for a in data['articles'] if a['cat']=='start'],lang,out/('uniai-setup-'+lang+'-'+data['version']+'.pdf')))
(out.parent/'pdf-report.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'pdfs':len(rows),'pages':sum(r['pages']for r in rows)},ensure_ascii=False))
