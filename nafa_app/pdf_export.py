from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer


def make_pdf(title, sections):
    out = BytesIO()
    doc = SimpleDocTemplate(out, pagesize=A4, rightMargin=42, leftMargin=42, topMargin=42, bottomMargin=45)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Brand', fontName='Helvetica-Bold', fontSize=22, leading=27, textColor=colors.HexColor('#163D67'), spaceAfter=18))
    styles['BodyText'].leading = 15
    story = [Paragraph(escape(title), styles['Brand'])]
    for heading, body in sections:
        story.append(Paragraph(escape(str(heading)), styles['Heading2']))
        story.append(Paragraph(escape(str(body)).replace('\n', '<br/>'), styles['BodyText']))
        story.append(Spacer(1, 10))
    def footer(canvas, doc):
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(colors.HexColor('#526279'))
        canvas.drawString(42, 25, 'NAFA Repère | Prototype informatif | Contact CMA : 3006')
        canvas.drawRightString(A4[0]-42, 25, str(doc.page))
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return out.getvalue()
