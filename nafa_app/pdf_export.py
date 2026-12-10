"""CMA-branded, paginated summary. User text is always escaped."""
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.utils import ImageReader

BLUE = colors.HexColor('#17365D')
RED = colors.HexColor('#D8232A')
LIGHT = colors.HexColor('#F5F7FA')
TEXT = colors.HexColor('#263445')
MUTED = colors.HexColor('#667085')
LOGO = Path(__file__).parent / 'assets' / 'logo_cma.png'
W, H = A4


def make_pdf(title, sections):
    out = BytesIO()
    doc = SimpleDocTemplate(out, pagesize=A4, rightMargin=42, leftMargin=42, topMargin=106, bottomMargin=65,
                           title='CMA NAFA Repère - Fiche de vérification', author='CMA Nouvelle-Aquitaine - Gironde')
    styles = getSampleStyleSheet()
    specs = {
        'TitleCMA': dict(fontName='Helvetica-Bold',fontSize=25,leading=29,textColor=BLUE,spaceAfter=10),
        'Kicker': dict(fontName='Helvetica-Bold',fontSize=8,leading=12,textColor=RED,spaceAfter=8),
        'SectionCMA': dict(fontName='Helvetica-Bold',fontSize=12,leading=16,textColor=BLUE,spaceBefore=15,spaceAfter=8,keepWithNext=True),
        'BodyCMA': dict(fontName='Helvetica',fontSize=10,leading=15,textColor=TEXT,spaceAfter=7,splitLongWords=True),
        'SmallCMA': dict(fontName='Helvetica',fontSize=8,leading=12,textColor=MUTED,spaceAfter=6,splitLongWords=True),
        'LabelCMA': dict(fontName='Helvetica-Bold',fontSize=8,leading=11,textColor=MUTED,spaceAfter=7),
        'CodeCMA': dict(fontName='Helvetica-Bold',fontSize=19,leading=24,textColor=BLUE,spaceAfter=6),
        'WhiteCMA': dict(fontName='Helvetica',fontSize=10,leading=15,textColor=colors.white),
    }
    for name, kw in specs.items(): styles.add(ParagraphStyle(name=name,**kw))
    def p(value,style='BodyCMA'):
        return Paragraph(escape(str(value)).replace('\n','<br/>'),styles[style])
    data = dict(sections)
    story = [p('RÉFORME 2027 / ACCOMPAGNEMENT DES ENTREPRISES','Kicker'), p('Votre fiche de vérification','TitleCMA'), p('Comprendre les codes, identifier les points à vérifier et préparer la suite.','BodyCMA')]
    if data.get('Consultation'): story.append(p('Établie le '+data['Consultation'],'SmallCMA'))
    story.append(Spacer(1,8))
    identity = data.get('Établissement') or data.get('Code de départ') or data.get('Mode') or 'Analyse de correspondance'
    box = Table([[p('VOTRE ÉTABLISSEMENT' if data.get('Établissement') else 'VOTRE RECHERCHE','LabelCMA')],[p(identity)]],colWidths=[W-84])
    box.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),LIGHT),('BOX',(0,0),(-1,-1),.6,colors.HexColor('#DDE3EA')),('LEFTPADDING',(0,0),(-1,-1),14),('RIGHTPADDING',(0,0),(-1,-1),14),('TOPPADDING',(0,0),(-1,0),12),('BOTTOMPADDING',(0,-1),(-1,-1),12)]))
    story.append(box)
    story.append(p('01 / Vos codes d’activité','SectionCMA'))
    before = data.get('NAFA de départ') or data.get('Code de départ') or 'Non disponible'
    after = data.get('NAFA 2025 retourné par CMA France') or ('À déterminer selon l’activité' if data.get('Correspondances possibles') else 'Non disponible')
    def card(label,value):
        code,sep,desc = str(value).partition(' — ')
        return [p(label,'LabelCMA'),p(code,'CodeCMA' if len(code)<30 else 'BodyCMA'),p(desc,'BodyCMA')]
    table=Table([[card('NAFA / APRM DE DÉPART',before),card('NAFA 2025 / RÉSULTAT CMA',after)]],colWidths=[(W-84)/2]*2)
    table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(0,0),LIGHT),('BACKGROUND',(1,0),(1,0),colors.HexColor('#FCF1F2')),('LINEABOVE',(0,0),(0,0),3,BLUE),('LINEABOVE',(1,0),(1,0),3,RED),('LEFTPADDING',(0,0),(-1,-1),13),('RIGHTPADDING',(0,0),(-1,-1),13),('TOPPADDING',(0,0),(-1,-1),14),('BOTTOMPADDING',(0,0),(-1,-1),14)]))
    story.append(table)
    ape = [f'{key} : {data[key]}' for key in ['APE — champ principal','APE NAF 2025'] if key in data]
    if ape: story.extend([Spacer(1,8),p('  |  '.join(ape),'SmallCMA')])
    rule = data.get('Règle de conversion')
    if rule:
        story.append(p('Règle de conversion : '+rule,'SmallCMA'))
    story.append(p('02 / Votre prochaine démarche','SectionCMA'))
    orientation = data.get('Orientation','Comparez les libellés avec l’activité réelle et demandez une vérification à la CMA si nécessaire.')
    # Keep URLs in the source section, not in the prominent action box.
    action_lines = [x for x in orientation.split('\n') if not x.startswith('https://')]
    action=Table([[p('\n'.join(action_lines),'BodyCMA')]],colWidths=[W-84])
    action.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),LIGHT),('LINEBEFORE',(0,0),(0,-1),3,RED),('LEFTPADDING',(0,0),(-1,-1),14),('RIGHTPADDING',(0,0),(-1,-1),14),('TOPPADDING',(0,0),(-1,-1),12),('BOTTOMPADDING',(0,0),(-1,-1),12)]))
    story.append(action)
    story.extend([Spacer(1,12),p('Résultat informatif • Aucune correction administrative n’a été transmise.','SmallCMA')])
    story.append(PageBreak())
    story.extend([p('VOTRE DOSSIER / ÉLÉMENTS À CONSERVER','Kicker'),p('Précisions & suivi','TitleCMA')])
    detail_keys=['Mode','Déclaration de l’utilisateur','Précisions de l’utilisateur','Autre libellé envisagé — à vérifier','Correspondances possibles']
    for key in detail_keys:
        if data.get(key):
            story.extend([p(key,'SectionCMA'),p(data[key])])
    # Preserve arbitrary additional sections, including long free-text content.
    handled=set(detail_keys+['Établissement','Code de départ','NAFA de départ','NAFA 2025 retourné par CMA France','APE — champ principal','APE NAF 2025','Consultation','Règle de conversion','Orientation','Version','Source','Portée du document'])
    for key,value in sections:
        if key not in handled:
            story.extend([p(key,'SectionCMA'),p(value)])
    story.append(p('Préparer votre échange avec la CMA','SectionCMA'))
    for i, text in enumerate(['Votre SIRET et le résultat de cette vérification.','Une description précise des activités réellement exercées.','Les justificatifs de déclaration et, le cas échéant, la date d’un changement d’activité.'],1):
        story.append(p(f'{i:02d}   {text}'))
    story.append(p('Sources & traçabilité','SectionCMA'))
    for key in ['Version','Source']:
        if data.get(key): story.append(p(key+' : '+data[key],'SmallCMA'))
    for line in orientation.split('\n'):
        if line.startswith('https://'):story.append(p('Procédure : '+line,'SmallCMA'))
    story.append(p('Vérification nationale : https://data.artisanat.fr/simulateur/','SmallCMA'))
    story.append(p(data.get('Portée du document','Ce document est une aide à la vérification. Il ne constitue pas une décision d’attribution ni une validation des conditions d’exercice du métier.'),'SmallCMA'))
    def decorate(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(RED);canvas.rect(0,H-6,W,6,fill=1,stroke=0)
        if LOGO.exists():
            img=ImageReader(str(LOGO));iw,ih=img.getSize();lw=146;lh=lw*ih/iw
            canvas.drawImage(img,42,H-25-lh,width=lw,height=lh,mask='auto')
        canvas.setFillColor(BLUE);canvas.setFont('Helvetica-Bold',10)
        canvas.drawRightString(W-42,H-35,'CMA NAFA REPÈRE')
        canvas.setFillColor(MUTED);canvas.setFont('Helvetica',8)
        canvas.drawRightString(W-42,H-49,'Nouvelle-Aquitaine • Gironde')
        canvas.drawRightString(W-42,H-62,'Réforme des codes d’activité | 2027')
        canvas.setStrokeColor(colors.HexColor('#DDE3EA'));canvas.line(42,H-86,W-42,H-86)
        canvas.setFillColor(BLUE);canvas.rect(0,0,W,44,fill=1,stroke=0)
        canvas.setFillColor(colors.white);canvas.setFont('Helvetica-Bold',10)
        canvas.drawString(42,25,'Votre CMA vous accompagne : 3006')
        canvas.setFont('Helvetica',7);canvas.drawString(42,13,'Service et appel gratuits • Document d’aide à la vérification')
        canvas.drawRightString(W-42,20,f'CMA NAFA Repère  |  {doc.page}')
        canvas.restoreState()
    doc.build(story,onFirstPage=decorate,onLaterPages=decorate)
    return out.getvalue()
