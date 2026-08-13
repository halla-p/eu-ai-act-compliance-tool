from fpdf import FPDF
from logic.rules import ComplianceContext

class ComplianceReportPDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 14)
        self.cell(0, 10, 'EU AI Act Compliance Assessment Report', border=0, align='C')
        self.ln(12)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', border=0, align='C')

def generate_pdf_report(ctx: ComplianceContext) -> bytes:
    pdf = ComplianceReportPDF()
    pdf.add_page()

    # Metadata Block
    pdf.set_font('Helvetica', 'B', 11)
    pdf.cell(40, 7, 'Assessed Role:', border=0)
    pdf.set_font('Helvetica', '', 11)
    pdf.cell(0, 7, ctx.role.value, border=0)
    pdf.ln(6)

    pdf.set_font('Helvetica', 'B', 11)
    pdf.cell(40, 7, 'Scope Status:', border=0)
    pdf.set_font('Helvetica', '', 11)
    status_text = "IN SCOPE" if ctx.is_in_scope else "OUT OF SCOPE"
    pdf.cell(0, 7, status_text, border=0)
    pdf.ln(6)

    pdf.set_font('Helvetica', 'B', 11)
    pdf.cell(40, 7, 'Risk Tier(s):', border=0)
    pdf.set_font('Helvetica', '', 11)
    tiers = ", ".join(ctx.risk_tiers) if ctx.risk_tiers else "N/A (Out of Scope)"
    pdf.cell(0, 7, tiers, border=0)
    pdf.ln(10)

    # Divider Line
    pdf.set_draw_color(200, 200, 200)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(6)

    # Section 1: Scope Explanation
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 8, '1. Scope & Status Explanation', border=0)
    pdf.ln(6)

    pdf.set_font('Helvetica', '', 10)
    pdf.multi_cell(0, 5, ctx.scope_reason)
    pdf.ln(3)

    for w in ctx.warnings:
        pdf.set_font('Helvetica', 'I', 9)
        pdf.multi_cell(0, 5, f"Note: {w}")
        pdf.ln(2)

    pdf.ln(4)

    # Section 2: Legal Obligations
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 8, '2. Mandatory Legal Obligations', border=0)
    pdf.ln(6)

    if not ctx.obligations:
        pdf.set_font('Helvetica', '', 10)
        pdf.cell(0, 6, 'No specific obligations triggered under this configuration.', border=0)
        pdf.ln(6)
    else:
        for ob in ctx.obligations:
            pdf.set_font('Helvetica', 'B', 10)
            pdf.cell(0, 6, f"[{ob.article}] {ob.title}", border=0)
            pdf.ln(5)
            pdf.set_font('Helvetica', '', 9)
            pdf.multi_cell(0, 5, ob.description)
            pdf.ln(4)

    return bytes(pdf.output())
