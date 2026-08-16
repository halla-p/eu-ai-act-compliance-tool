from datetime import datetime
from fpdf import FPDF
from logic.rules import ComplianceContext, Role

class ComplianceReportPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=18)

    def header(self):
        # Top branding bar
        self.set_fill_color(0, 68, 148)  # EU Blue
        self.rect(0, 0, 210, 8, 'F')

        self.set_y(12)
        self.set_font('Helvetica', 'B', 15)
        self.set_text_color(30, 41, 59)
        self.cell(0, 8, 'EU AI Act Compliance Assessment Report', border=0, align='L')
        self.ln(6)

        self.set_font('Helvetica', '', 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 8, 'REGULATION (EU) 2024/1689 DIAGNOSTIC AUDIT', border=0, align='L')

        # Divider
        self.set_draw_color(226, 232, 240)
        self.set_line_width(0.5)
        self.line(10, 28, 200, 28)
        self.ln(8)

        # Footer / Legal Disclaimer
    def footer(self):
        self.set_y(-18)
        self.set_draw_color(226, 232, 240)
        self.line(10, 279, 200, 279)

        self.set_font('Helvetica', 'I', 7)
        self.set_text_color(148, 163, 184)
        self.cell(130, 8, 'Preliminary Screening | Not Formal Legal Advice | Not Affiliated with EU Institutions', border=0, align='L')
        self.cell(60, 8, f'Page {self.page_no()}', border=0, align='R')

    def draw_section_heading(self, title: str):
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(30, 41, 59)
        self.set_fill_color(241, 245, 249)
        self.cell(0, 7, f"  {title}", border=0, fill=True, align='L')
        self.ln(9)


def format_risk_tier(tiers: set) -> tuple:
    """Returns human-readable tier label and corresponding RGB badge colors."""
    if "UNACCEPTABLE_RISK" in tiers:
        return "UNACCEPTABLE RISK (PROHIBITED)", (220, 38, 38), (254, 242, 242)
    if "HIGH_RISK" in tiers:
        return "HIGH RISK (CHAPTER III)", (217, 119, 6), (254, 243, 199)
    if "SYSTEMIC_RISK" in tiers:
        return "SYSTEMIC RISK (GPAI)", (147, 51, 234), (243, 232, 255)
    if "LIMITED_RISK" in tiers:
        return "LIMITED RISK (SPECIFIC TRANSPARENCY)", (37, 99, 235), (239, 246, 255)
    return "MINIMAL / NO STATUTORY RISK", (22, 163, 74), (240, 253, 244)


def generate_pdf_report(ctx: ComplianceContext) -> bytes:
    pdf = ComplianceReportPDF()
    pdf.add_page()

    # --- EXECUTIVE SUMMARY CARD ---
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(226, 232, 240)
    pdf.rect(10, 27, 190, 36, 'DF')

    # Metadata Left Column
    pdf.set_xy(14, 35)
    pdf.set_font('Helvetica', 'B', 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(32, 5, 'ASSESSMENT DATE:', border=0)
    pdf.set_font('Helvetica', '', 9)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(50, 5, datetime.now().strftime("     %d %B %Y"), border=0)

    pdf.set_xy(14, 42)
    pdf.set_font('Helvetica', 'B', 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(32, 5, 'ASSESSED ROLE:', border=0)
    pdf.set_font('Helvetica', 'B', 9)
    pdf.set_text_color(15, 23, 42)
    role_display = ctx.role.value
    if ctx.role != ctx.initial_role:
        role_display += f" (Transformed from {ctx.initial_role.value})"
    pdf.cell(50, 5, role_display, border=0)

    pdf.set_xy(14, 49)
    pdf.set_font('Helvetica', 'B', 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(32, 5, 'TERRITORIAL SCOPE:', border=0)
    pdf.set_font('Helvetica', 'B', 9)
    if ctx.is_in_scope:
        pdf.set_text_color(22, 163, 74)
        pdf.cell(70, 5, '       IN SCOPE (Article 2)', border=0)
    else:
        pdf.set_text_color(220, 38, 38)
        pdf.cell(70, 5, '       OUT OF SCOPE', border=0)

    # Risk Badge Right Column
    tier_label, text_rgb, bg_rgb = format_risk_tier(ctx.risk_tiers)
    pdf.set_xy(110, 38)
    pdf.set_fill_color(*bg_rgb)
    pdf.set_draw_color(*text_rgb)
    pdf.rect(110, 38, 85, 14, 'DF')

    pdf.set_xy(110, 42)
    pdf.set_font('Helvetica', 'B', 8)
    pdf.set_text_color(*text_rgb)
    pdf.cell(85, 6, tier_label, border=0, align='C')

    pdf.set_y(74)

    # --- SCOPE & ROLE REASONING ---
    pdf.draw_section_heading("1. Jurisdictional & Scope Assessment")

    pdf.set_font('Helvetica', '', 9)
    pdf.set_text_color(51, 65, 85)
    pdf.multi_cell(0, 5, ctx.scope_reason)
    pdf.ln(3)

    if ctx.warnings:
        for w in ctx.warnings:
            pdf.set_fill_color(254, 243, 199)
            pdf.set_draw_color(245, 158, 11)
            pdf.set_text_color(146, 64, 14)
            pdf.set_font('Helvetica', 'I', 8.5)
            pdf.multi_cell(0, 5, f"Notice: {w}", border=1, fill=True)
            pdf.ln(3)

    pdf.ln(4)

    # --- MANDATORY STATUTORY OBLIGATIONS ---
    pdf.draw_section_heading("2. Mandatory Legal Obligations")

    if not ctx.obligations:
        pdf.set_font('Helvetica', '', 9)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(0, 6, 'No direct statutory obligations triggered under this configuration.', border=0)
        pdf.ln(8)
    else:
        for ob in ctx.obligations:
            # Obligation Item Card
            pdf.set_fill_color(255, 255, 255)
            pdf.set_draw_color(203, 213, 225)
            pdf.set_font('Helvetica', 'B', 9)
            pdf.set_text_color(30, 41, 59)
            pdf.cell(0, 6, f"[{ob.article}]  {ob.title}", border='B')
            pdf.ln(8)

            pdf.set_font('Helvetica', '', 8.5)
            pdf.set_text_color(71, 85, 105)
            pdf.multi_cell(0, 4.5, ob.description)
            pdf.ln(4)

    pdf.ln(4)

    # --- RECOMMENDED COMPLIANCE ROADMAP ---
    pdf.draw_section_heading("3. Recommended Compliance Next Steps")

    pdf.set_font('Helvetica', '', 8.5)
    pdf.set_text_color(51, 65, 85)

    if "UNACCEPTABLE_RISK" in ctx.risk_tiers:
        next_steps = [
            "Cease placing on the market, putting into service, or operating this system within the EU immediately.",
            "Conduct legal audit to determine whether non-prohibited architectural alternatives exist under Article 5 exceptions."
        ]
    elif "HIGH_RISK" in ctx.risk_tiers:
        next_steps = [
            "Establish and maintain a continuous Risk Management System throughout the AI lifecycle (Art. 9).",
            "Implement training, validation, and testing Data Governance protocols (Art. 10).",
            "Draft Annex IV Technical Documentation prior to commercial placement (Art. 11).",
            "Execute mandatory Conformity Assessment and register the system in the EU AI Database (Arts. 43 & 71)."
        ]
    elif "LIMITED_RISK" in ctx.risk_tiers:
        next_steps = [
            "Implement user-facing notices disclosing AI interaction or synthetic media generation (Art. 50).",
            "Apply machine-readable watermarking and provenance markers to AI-generated audiovisual content."
        ]
    else:
        next_steps = [
            "Maintain baseline organizational AI literacy measures for personnel operating AI tools (Art. 4).",
            "Consider voluntary adoption of harmonized standards and Codes of Conduct (Art. 95)."
        ]

    for step in next_steps:
        pdf.cell(5, 5, chr(149), border=0)
        pdf.multi_cell(0, 5, step)
        pdf.ln(1)

    return bytes(pdf.output())
