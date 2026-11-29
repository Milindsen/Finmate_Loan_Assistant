"""FinMate's original ReportLab letter generator, updated for fictional demo offers."""
from datetime import datetime, timezone
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


class SanctionLetterGenerator:
    def generate_letter(self, customer_details, loan_details):
        """Return a watermarked single-page PDF for a completed, approved demo."""
        if loan_details["status"] != "approved" or loan_details["stage"] != "decision":
            raise ValueError("Only approved demonstration applications receive a letter.")
        out = BytesIO()
        doc = SimpleDocTemplate(out,pagesize=A4,leftMargin=52,rightMargin=52,
                                topMargin=62,bottomMargin=52,title="FinMate | Demonstration sanction letter")
        ink = colors.HexColor("#142d29")
        body = ParagraphStyle("Body",fontName="Helvetica",fontSize=11,leading=16,textColor=ink)
        title = ParagraphStyle("Title",parent=body,fontName="Helvetica-Bold",fontSize=25,leading=32)
        issued = datetime.fromtimestamp(loan_details["history"]["decision"],timezone.utc).strftime("%d %B %Y")
        name = customer_details["name"]
        story = [Paragraph("FINMATE  /  LENDING WORKSPACE",body),Spacer(1,32),
                 Paragraph("Demonstration sanction letter",title),Spacer(1,12),
                 Paragraph(f"Issued {issued} UTC",body),Spacer(1,28),
                 Paragraph(f"Dear {name},",body),Spacer(1,8),
                 Paragraph("Your fictional application reached the approved stage in the FinMate simulator. "
                           "The figures below record the terms used for this exercise.",body),Spacer(1,22)]
        table = Table([
            ["Sample applicant",name],
            ["Simulated principal",f"INR {loan_details['amount']:,}"],
            ["Fixed annual rate",f"{loan_details['annual_rate']}%"],
            ["Term",f"{loan_details['tenure']} months"],
            ["Monthly instalment",f"INR {loan_details['emi']:,}"],
            ["Application reference",loan_details["id"]],
        ],colWidths=[170,310],hAlign="LEFT")
        table.setStyle(TableStyle([
            ("FONTNAME",(0,0),(0,-1),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,-1),10),
            ("TEXTCOLOR",(0,0),(-1,-1),ink),("TOPPADDING",(0,0),(-1,-1),10),
            ("BOTTOMPADDING",(0,0),(-1,-1),10),("LINEBELOW",(0,0),(-1,-1),0.5,colors.lightgrey)]))
        story.extend([table,Spacer(1,30),Paragraph("Demonstration only. This sample letter carries no lending "
                       "commitment and cannot be used to request a disbursement.",body)])

        def watermark(canvas, _doc):
            canvas.saveState()
            canvas.translate(A4[0]/2,A4[1]/2)
            canvas.rotate(36)
            canvas.setFillColor(colors.HexColor("#e8eeeb"))
            canvas.setFont("Helvetica-Bold",48)
            canvas.drawCentredString(0,0,"FICTIONAL SAMPLE")
            canvas.restoreState()

        doc.build(story,onFirstPage=watermark)
        out.seek(0)
        return out
