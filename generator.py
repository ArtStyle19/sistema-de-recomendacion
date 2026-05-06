#!/usr/bin/env python3
"""Generate TUISP Platform Guide PDF — professional technical documentation."""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm, mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, Image as RLImage, KeepTogether
)
from reportlab.platypus.flowables import Flowable
from reportlab.lib.colors import HexColor, white, black
from reportlab.pdfgen import canvas
import io

# ── Brand Colors (from logo + palette) ──────────────────────────────────────
DARK_BG   = HexColor("#1a1a2e")   # very dark navy (logo bg)
PURPLE    = HexColor("#7B2FBE")   # primary purple (palette)
PURPLE_LT = HexColor("#9B45D4")   # lighter purple
MAGENTA   = HexColor("#C850C0")   # magenta accent (palette highlight)
WHITE     = HexColor("#FFFFFF")
GRAY_LT   = HexColor("#F5F4F9")   # light lavender-gray for alt rows
GRAY_MED  = HexColor("#E0D9F0")   # medium lavender-gray
GRAY_DARK = HexColor("#6B6B8A")   # muted text
CODE_BG   = HexColor("#1E1E2E")   # dark code block
CODE_TEXT = HexColor("#C0C0E0")   # code text
BORDER    = HexColor("#D0C8E8")   # table border

W, H = A4  # 595.27 x 841.89 pt

# ─────────────────────────────────────────────────────────────────────────────
# Custom Flowables
# ─────────────────────────────────────────────────────────────────────────────

class HLine(Flowable):
    def __init__(self, width=None, color=BORDER, thickness=0.5):
        super().__init__()
        self.line_width = width
        self.color = color
        self.thickness = thickness
        self.width = width or 0
        self.height = 4

    def draw(self):
        self.canv.setStrokeColor(self.color)
        self.canv.setLineWidth(self.thickness)
        w = self.line_width or self.width
        self.canv.line(0, 2, w, 2)


class SectionHeader(Flowable):
    """Colored section header bar."""
    def __init__(self, text, level=1, width=None):
        super().__init__()
        self.text = text
        self.level = level
        self.line_width = width or (W - 4*cm)
        if level == 1:
            self.height = 28
            self.bg = PURPLE
            self.fg = WHITE
            self.fs = 13
        elif level == 2:
            self.height = 22
            self.bg = HexColor("#EDE7F6")
            self.fg = PURPLE
            self.fs = 11
        else:
            self.height = 18
            self.bg = GRAY_LT
            self.fg = DARK_BG
            self.fs = 9.5

    def draw(self):
        c = self.canv
        c.setFillColor(self.bg)
        c.roundRect(0, 0, self.line_width, self.height, 4, fill=1, stroke=0)
        if self.level == 1:
            c.setFillColor(MAGENTA)
            c.roundRect(0, 0, 5, self.height, 2, fill=1, stroke=0)
        c.setFillColor(self.fg)
        c.setFont("Helvetica-Bold", self.fs)
        c.drawString(12, 8, self.text)


class StatusBadge(Flowable):
    """Inline colored badge."""
    def __init__(self, text, color=PURPLE):
        super().__init__()
        self.text = text
        self.color = color
        self.width = len(text) * 6.5 + 14
        self.height = 14

    def draw(self):
        c = self.canv
        c.setFillColor(self.color)
        c.roundRect(0, 1, self.width, 12, 3, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont("Helvetica-Bold", 7)
        c.drawString(7, 4, self.text)


class CodeBlock(Flowable):
    """Dark-themed monospace code block."""
    def __init__(self, code, width=None):
        super().__init__()
        self.code = code
        self.block_width = width or (W - 4*cm)
        lines = code.strip().split('\n')
        self.lines = lines
        self.height = len(lines) * 11 + 16

    def draw(self):
        c = self.canv
        c.setFillColor(CODE_BG)
        c.roundRect(0, 0, self.block_width, self.height, 5, fill=1, stroke=0)
        c.setStrokeColor(HexColor("#3A3A5A"))
        c.setLineWidth(0.5)
        c.roundRect(0, 0, self.block_width, self.height, 5, fill=0, stroke=1)
        # line numbers area
        c.setFillColor(HexColor("#252540"))
        c.rect(0, 0, 28, self.height, fill=1, stroke=0)
        c.setFillColor(CODE_TEXT)
        c.setFont("Courier", 7.5)
        y = self.height - 11
        for i, line in enumerate(self.lines):
            c.setFillColor(HexColor("#555570"))
            c.setFont("Courier", 6.5)
            c.drawString(4, y, str(i+1))
            c.setFillColor(CODE_TEXT)
            c.setFont("Courier", 7.5)
            # color keywords
            c.drawString(32, y, line)
            y -= 11


class ArchDiagram(Flowable):
    """Architecture diagram for the 8-service Docker stack."""
    def __init__(self, width=None):
        super().__init__()
        self.block_width = width or (W - 4*cm)
        self.height = 310

    def _box(self, c, x, y, w, h, label, sublabel=None, fill=PURPLE, text_color=WHITE, radius=5):
        c.setFillColor(fill)
        c.roundRect(x, y, w, h, radius, fill=1, stroke=0)
        c.setFillColor(text_color)
        c.setFont("Helvetica-Bold", 8)
        ty = y + h/2 + (4 if sublabel else 0)
        c.drawCentredString(x + w/2, ty, label)
        if sublabel:
            c.setFont("Helvetica", 6.5)
            c.setFillColor(HexColor("#D0D0F0") if text_color == WHITE else GRAY_DARK)
            c.drawCentredString(x + w/2, y + h/2 - 8, sublabel)

    def _arrow(self, c, x1, y1, x2, y2):
        c.setStrokeColor(MAGENTA)
        c.setLineWidth(1)
        c.line(x1, y1, x2, y2)

    def draw(self):
        c = self.canv
        W = self.block_width
        # Outer container
        c.setFillColor(HexColor("#F0EBF8"))
        c.roundRect(0, 0, W, self.height, 8, fill=1, stroke=0)
        c.setStrokeColor(BORDER)
        c.setLineWidth(1)
        c.roundRect(0, 0, W, self.height, 8, fill=0, stroke=1)
        # Title
        c.setFillColor(DARK_BG)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(14, self.height - 20, "Docker Compose Stack — 8 Servicios")

        margin = 20
        inner = W - 2*margin

        # Row 1: Infra services
        bw = inner/4 - 6
        bh = 40
        y1 = self.height - 75
        boxes1 = [
            ("postgres", ":5432", HexColor("#3F51B5")),
            ("redis", ":6379", HexColor("#F44336")),
            ("celery-beat", "scheduler", HexColor("#FF9800")),
            ("flower", ":5555", HexColor("#4CAF50")),
        ]
        for i, (lbl, sub, col) in enumerate(boxes1):
            x = margin + i*(bw+8)
            self._box(c, x, y1, bw, bh, lbl, sub, col)

        # Row 2: Backend
        y2 = y1 - 65
        self._box(c, margin, y2, inner, 50, "backend (FastAPI :8000)",
                  "app/main.py · alembic · JWT auth · MP integration", PURPLE)
        # arrow up from backend to infra
        self._arrow(c, W/2, y2+50, W/2, y1)

        # Row 3: Celery worker
        y3 = y2 - 65
        cw = inner/2 - 4
        self._box(c, margin, y3, cw, 50, "celery-worker",
                  "queues: network, billing, gateway", HexColor("#6A1B9A"))
        # Mercado Pago box
        self._box(c, margin + cw + 8, y3, cw, 50, "Mercado Pago API",
                  "api.mercadopago.com", HexColor("#009EE3"))

        # Row 4: Frontend
        y4 = y3 - 60
        self._box(c, margin, y4, inner, 45, "frontend (Next.js :3000)",
                  "/api/* → http://backend:8000 (rewrite)", HexColor("#1976D2"))

        # Arrows
        self._arrow(c, margin + cw/2, y3, margin + cw/2, y2)
        self._arrow(c, margin + cw + 8 + cw/2, y3+25, margin + inner, y2+25)


class BillingFlowDiagram(Flowable):
    """Billing lifecycle flow: draft → paid."""
    def __init__(self, width=None):
        super().__init__()
        self.block_width = width or (W - 4*cm)
        self.height = 80

    def draw(self):
        c = self.canv
        states = [
            ("draft", HexColor("#90A4AE")),
            ("pending", HexColor("#FF9800")),
            ("partial", HexColor("#2196F3")),
            ("paid", HexColor("#4CAF50")),
        ]
        W = self.block_width
        bw = 70
        bh = 30
        gap = (W - len(states)*(bw+30)) / 2
        y = 25
        for i, (st, col) in enumerate(states):
            x = gap + i*(bw+30)
            c.setFillColor(col)
            c.roundRect(x, y, bw, bh, 5, fill=1, stroke=0)
            c.setFillColor(WHITE)
            c.setFont("Helvetica-Bold", 8)
            c.drawCentredString(x+bw/2, y+10, st)
            if i < len(states)-1:
                ax = x + bw + 2
                ay = y + bh/2
                c.setStrokeColor(GRAY_DARK)
                c.setLineWidth(1)
                c.line(ax, ay, ax+26, ay)
                c.setFillColor(GRAY_DARK)
                c.polygon([ax+26, ay, ax+20, ay+4, ax+20, ay-4], fill=1, stroke=0)

        # overdue branch
        c.setFillColor(HexColor("#F44336"))
        c.roundRect(gap + bw + 30, 5, bw, 22, 5, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont("Helvetica", 7)
        c.drawCentredString(gap + bw + 30 + bw/2, 12, "overdue")

        # void label
        c.setFillColor(GRAY_DARK)
        c.setFont("Helvetica-Oblique", 7)
        c.drawString(10, 60, "void (cualquier estado antes de paid)")


class MPFlowDiagram(Flowable):
    """Simplified Mercado Pago payment flow."""
    def __init__(self, width=None):
        super().__init__()
        self.block_width = width or (W - 4*cm)
        self.height = 220

    def draw(self):
        c = self.canv
        W = self.block_width

        actors = [("Frontend", 80), ("Backend", W/2), ("Mercado Pago", W-80)]
        # Actor headers
        for name, x in actors:
            c.setFillColor(PURPLE if name == "Backend" else HexColor("#009EE3") if name == "Mercado Pago" else DARK_BG)
            c.roundRect(x-45, self.height-28, 90, 24, 4, fill=1, stroke=0)
            c.setFillColor(WHITE)
            c.setFont("Helvetica-Bold", 8)
            c.drawCentredString(x, self.height-13, name)
            # Lifeline
            c.setStrokeColor(BORDER)
            c.setDash([3, 3])
            c.setLineWidth(0.7)
            c.line(x, self.height-28, x, 8)
            c.setDash()

        steps = [
            (160, 145, "1. POST create-preference", PURPLE),
            (W-160, 145, "Preference creada", HexColor("#009EE3")),
            (W/2-40, 120, "2. ← init_point URL", PURPLE),
            (80, 100, "3. Redirect a MP", DARK_BG),
            (W-80, 80, "4. Customer paga", HexColor("#009EE3")),
            (80, 60, "5. Browser redirect", DARK_BG),
            (W/2, 45, "6. reconcile-return", PURPLE),
            (W/2, 30, "7. GET payment status", PURPLE),
        ]
        for x, y, label, col in steps:
            c.setFillColor(col)
            c.setFont("Helvetica", 7)
            c.drawCentredString(x, y, label)

        # Arrows
        arrow_data = [
            (80, 148, W/2, 148),
            (W/2, 148, W-80, 148),
            (W-80, 123, W/2, 123),
            (80, 103, W/2, 103),
            (W-80, 83, 80, 83),
            (80, 63, W/2, 63),
            (80, 48, W/2, 48),
        ]
        c.setStrokeColor(MAGENTA)
        c.setLineWidth(0.8)
        for x1,y1,x2,y2 in arrow_data:
            c.line(x1, y1, x2, y2)


# ─────────────────────────────────────────────────────────────────────────────
# Styles
# ─────────────────────────────────────────────────────────────────────────────

def make_styles():
    base = getSampleStyleSheet()
    s = {}

    s['body'] = ParagraphStyle(
        'body', parent=base['Normal'],
        fontSize=9, leading=14, textColor=HexColor("#2D2D4E"),
        fontName='Helvetica', spaceAfter=6
    )
    s['body_small'] = ParagraphStyle(
        'body_small', parent=s['body'], fontSize=8, leading=12, textColor=GRAY_DARK
    )
    s['bold'] = ParagraphStyle(
        'bold', parent=s['body'], fontName='Helvetica-Bold'
    )
    s['italic'] = ParagraphStyle(
        'italic', parent=s['body'], fontName='Helvetica-Oblique', textColor=GRAY_DARK
    )
    s['note'] = ParagraphStyle(
        'note', parent=s['body'], fontSize=8, leading=12,
        textColor=HexColor("#5A3A7E"), fontName='Helvetica-Oblique',
        leftIndent=12, borderPad=4,
        backColor=HexColor("#F3EEF9"), borderColor=PURPLE_LT, borderWidth=0
    )
    s['toc_h1'] = ParagraphStyle(
        'toc_h1', parent=s['body'], fontName='Helvetica-Bold',
        fontSize=10, textColor=PURPLE, spaceBefore=4
    )
    s['toc_h2'] = ParagraphStyle(
        'toc_h2', parent=s['body'], fontSize=9, leftIndent=16, textColor=GRAY_DARK
    )
    s['cover_title'] = ParagraphStyle(
        'cover_title', parent=base['Normal'],
        fontSize=28, fontName='Helvetica-Bold', textColor=WHITE,
        alignment=TA_CENTER, leading=36
    )
    s['cover_sub'] = ParagraphStyle(
        'cover_sub', parent=base['Normal'],
        fontSize=14, fontName='Helvetica', textColor=HexColor("#D0B0FF"),
        alignment=TA_CENTER, leading=20
    )
    s['cover_meta'] = ParagraphStyle(
        'cover_meta', parent=base['Normal'],
        fontSize=9, fontName='Helvetica', textColor=HexColor("#A080C0"),
        alignment=TA_CENTER
    )
    s['label'] = ParagraphStyle(
        'label', parent=s['body'],
        fontSize=8, fontName='Helvetica-Bold', textColor=PURPLE
    )
    return s


# ─────────────────────────────────────────────────────────────────────────────
# Table helpers
# ─────────────────────────────────────────────────────────────────────────────

def make_table(data, col_widths, header_bg=PURPLE, stripe=True):
    style_cmds = [
        ('BACKGROUND', (0,0), (-1,0), header_bg),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 8),
        ('ROWBACKGROUND', (0,1), (-1,-1), [WHITE, GRAY_LT] if stripe else WHITE),
        ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,1), (-1,-1), 8),
        ('TEXTCOLOR', (0,1), (-1,-1), HexColor("#2D2D4E")),
        ('GRID', (0,0), (-1,-1), 0.4, BORDER),
        ('ROWBACKGROUND', (0,0), (-1,0), header_bg),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUND', (0,1), (-1,-1), [WHITE, GRAY_LT]),
    ]
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle(style_cmds))
    return t


def para(text, style):
    return Paragraph(text, style)


# ─────────────────────────────────────────────────────────────────────────────
# Page templates
# ─────────────────────────────────────────────────────────────────────────────

LOGO_PATH = './tuisp.jpg'
OUTPUT_PATH = 'tuisp.pdf'

def on_page(canvas_obj, doc, styles):
    canvas_obj.saveState()
    page = doc.page

    if page == 1:
        # Cover page background
        canvas_obj.setFillColor(DARK_BG)
        canvas_obj.rect(0, 0, W, H, fill=1, stroke=0)

        # Purple gradient top strip
        canvas_obj.setFillColor(PURPLE)
        canvas_obj.rect(0, H-6, W, 6, fill=1, stroke=0)

        # Magenta accent left strip
        canvas_obj.setFillColor(MAGENTA)
        canvas_obj.rect(0, 0, 6, H, fill=1, stroke=0)

        # Grid pattern (decorative)
        canvas_obj.setStrokeColor(HexColor("#2A2A4E"))
        canvas_obj.setLineWidth(0.3)
        for i in range(0, int(W)+1, 30):
            canvas_obj.line(i, 0, i, H)
        for j in range(0, int(H)+1, 30):
            canvas_obj.line(0, j, W, j)

        # Decorative circles
        canvas_obj.setFillColor(HexColor("#2D1B69"))
        canvas_obj.circle(W-80, 80, 120, fill=1, stroke=0)
        canvas_obj.setFillColor(HexColor("#1A1040"))
        canvas_obj.circle(W-60, 60, 80, fill=1, stroke=0)
    else:
        # Header bar
        canvas_obj.setFillColor(DARK_BG)
        canvas_obj.rect(0, H-30, W, 30, fill=1, stroke=0)
        canvas_obj.setFillColor(PURPLE)
        canvas_obj.rect(0, H-30, 5, 30, fill=1, stroke=0)

        # Logo in header
        try:
            canvas_obj.drawImage(LOGO_PATH, W-50, H-27, width=38, height=24,
                                 mask='auto', preserveAspectRatio=True)
        except:
            pass

        canvas_obj.setFillColor(WHITE)
        canvas_obj.setFont("Helvetica-Bold", 8)
        canvas_obj.drawString(14, H-19, "TUISP")
        canvas_obj.setFont("Helvetica", 8)
        canvas_obj.setFillColor(HexColor("#C0A0E0"))
        canvas_obj.drawString(55, H-19, "Platform Guide — Documentación Técnica")

        # Footer
        canvas_obj.setFillColor(GRAY_LT)
        canvas_obj.rect(0, 0, W, 20, fill=1, stroke=0)
        canvas_obj.setStrokeColor(BORDER)
        canvas_obj.setLineWidth(0.5)
        canvas_obj.line(0, 20, W, 20)

        canvas_obj.setFont("Helvetica", 7)
        canvas_obj.setFillColor(GRAY_DARK)
        canvas_obj.drawString(2*cm, 7, "TUISP Platform Guide  ·  Confidencial")
        canvas_obj.drawRightString(W - 2*cm, 7, f"Página {page - 1}")

    canvas_obj.restoreState()


# ─────────────────────────────────────────────────────────────────────────────
# Build content
# ─────────────────────────────────────────────────────────────────────────────

def build_story(styles, doc_width):
    story = []
    SP = lambda n=1: Spacer(1, n*6)

    def sh(text, level=1):
        return SectionHeader(text, level, width=doc_width)

    def cb(code):
        return CodeBlock(code, width=doc_width)

    def p(text, s='body'):
        return para(text, styles[s])

    def hr():
        return HLine(doc_width, BORDER, 0.5)

    # ────────────────────────────────────────────────────────────
    # PAGE 1: COVER
    # ────────────────────────────────────────────────────────────
    story.append(Spacer(1, 4*cm))

    # Logo
    story.append(RLImage(LOGO_PATH, width=3.5*cm, height=3.5*cm, hAlign='CENTER'))
    story.append(SP(3))

    story.append(para("TUISP", styles['cover_title']))
    story.append(SP(1))
    story.append(para("Platform Guide", styles['cover_sub']))
    story.append(SP(2))
    story.append(para("Documentación Técnica de la Plataforma", styles['cover_sub']))
    story.append(SP(4))

    cover_meta = [
        ["Versión", "1.0"],
        ["Fecha", "2026-05-06"],
        ["Audiencia", "Desarrolladores · DevOps"],
        ["Subsistemas", "Facturación · Mercado Pago"],
        ["Clasificación", "Confidencial — Uso Interno"],
    ]
    mt = Table(cover_meta, colWidths=[4*cm, 6*cm], hAlign='CENTER')
    mt.setStyle(TableStyle([
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTNAME', (1,0), (1,-1), 'Helvetica'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('TEXTCOLOR', (0,0), (0,-1), HexColor("#A080CC")),
        ('TEXTCOLOR', (1,0), (1,-1), WHITE),
        ('ROWBACKGROUND', (0,0), (-1,-1), [HexColor("#22224A"), HexColor("#1C1C3E")]),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ('GRID', (0,0), (-1,-1), 0.3, HexColor("#3A3A6A")),
    ]))
    story.append(mt)

    story.append(Spacer(1, 3*cm))
    story.append(para("El Equipo Líder en Consultoría de Redes Independientes", styles['cover_meta']))
    story.append(para("Estamos enfocados en el correcto funcionamiento de su infraestructura digital.", styles['cover_meta']))

    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────
    # TABLE OF CONTENTS
    # ────────────────────────────────────────────────────────────
    story.append(SP(1))
    story.append(sh("Tabla de Contenidos", 1))
    story.append(SP(2))

    toc = [
        ("1.", "Arquitectura de Servicios", True),
        ("", "1.1 Stack Docker Compose (8 servicios)", False),
        ("", "1.2 Flujo de datos general", False),
        ("2.", "Configuración — .env y Docker", True),
        ("", "2.1 Levantar el stack", False),
        ("", "2.2 Variables de entorno clave (backend)", False),
        ("", "2.3 Frontend configuration", False),
        ("3.", "Sistema de Facturación", True),
        ("", "3.1 Visión General y Modelos de Datos", False),
        ("", "3.2 Prepago — Ciclo completo", False),
        ("", "3.3 Postpago — Ciclo completo", False),
        ("", "3.4 Motor de Cobertura (BillingCoverageService)", False),
        ("", "3.5 Crédito y Pagos", False),
        ("", "3.6 Ciclo de Vida de una Factura", False),
        ("", "3.7 Celery Beat Schedule", False),
        ("4.", "Mercado Pago", True),
        ("", "4.1 Flujo End-to-End", False),
        ("", "4.2 Fases del pago (Frontend)", False),
        ("", "4.3 Endpoints de Mercado Pago", False),
        ("", "4.4 GatewayService — Métodos principales", False),
        ("", "4.5 Return Token (JWT)", False),
        ("", "4.6 Webhooks", False),
        ("", "4.7 Concurrencia y Bloqueos", False),
        ("", "4.8 Modelos de Datos (gateway)", False),
        ("5.", "Command Cheat Sheet", True),
        ("6.", "Troubleshooting", True),
        ("7.", "Archivos Clave", True),
    ]
    for num, title, is_h1 in toc:
        row_style = styles['toc_h1'] if is_h1 else styles['toc_h2']
        t_data = [[Paragraph(f"{num} {title}", row_style)]]
        t = Table(t_data, colWidths=[doc_width])
        bg = HexColor("#EDE7F6") if is_h1 else WHITE
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), bg),
            ('TOPPADDING', (0,0), (-1,-1), 2 if is_h1 else 1),
            ('BOTTOMPADDING', (0,0), (-1,-1), 2 if is_h1 else 1),
            ('LEFTPADDING', (0,0), (-1,-1), 0),
        ]))
        story.append(t)

    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────
    # SECTION 1: ARCHITECTURE
    # ────────────────────────────────────────────────────────────
    story.append(sh("1. Arquitectura de Servicios", 1))
    story.append(SP(2))

    story.append(p("La plataforma TUISP se ejecuta sobre <b>Docker Compose</b> con 8 servicios orquestados. "
                   "El backend es <b>FastAPI</b> sobre Python, el frontend es <b>Next.js</b>, "
                   "y las tareas asíncronas se procesan con <b>Celery</b> sobre Redis."))
    story.append(SP(2))

    story.append(ArchDiagram(width=doc_width))
    story.append(SP(2))

    story.append(sh("1.1 Stack de Servicios", 2))
    story.append(SP(1))

    svc_data = [
        ["Servicio", "Puerto", "Rol"],
        ["postgres", "5432", "Base de datos principal + tuisp_test para tests"],
        ["redis", "6379", "Celery broker, result backend, distributed locks"],
        ["backend", "8000", "FastAPI — API REST, JWT auth, MP integration"],
        ["celery-worker", "—", "Procesa tareas asíncronas (network, billing, gateway)"],
        ["celery-beat", "—", "Scheduler de tareas periódicas (crontab Lima)"],
        ["flower", "5555", "Dashboard de monitoreo de Celery"],
        ["frontend", "3000", "Next.js — staff admin, customer portal, public payment pages"],
        ["cloudflared", "—", "Tunnel opcional para pruebas con MP sandbox"],
    ]
    story.append(make_table(svc_data, [3.2*cm, 1.8*cm, doc_width-5*cm]))
    story.append(SP(2))

    story.append(sh("1.2 Flujo de Datos General", 2))
    story.append(SP(1))

    flows = [
        ("Staff UI", "POST /api/v1/admin/...", "backend", "PostgreSQL"),
        ("Customer UI", "POST /api/v1/customer/...", "backend", ""),
        ("MercadoPago", "POST webhook → /api/v1/admin/finance/.../webhook", "backend", "Celery"),
        ("Browser", "/pago/resultado?ref=...&rt=...", "frontend", "backend (public endpoint)"),
    ]
    flow_data = [["Origen", "Ruta / Acción", "Destino", "Resultado"]]
    for f in flows:
        flow_data.append(list(f))
    story.append(make_table(flow_data, [2.5*cm, 6.5*cm, 2.5*cm, 3.5*cm]))

    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────
    # SECTION 2: CONFIGURATION
    # ────────────────────────────────────────────────────────────
    story.append(sh("2. Configuración — .env y Docker", 1))
    story.append(SP(2))

    story.append(sh("2.1 Levantar el Stack", 2))
    story.append(SP(1))
    story.append(cb(
"""# Desarrollo local estándar
docker compose up --build

# Con Cloudflare Tunnel (app.guillermo.pe / api.guillermo.pe)
docker compose -f docker-compose.yml -f docker-compose.guillermito.yml up --build

# Bajar todo
docker compose down

# Bajar todo + borrar volúmenes (reset completo)
docker compose down -v"""
    ))
    story.append(SP(2))

    story.append(sh("2.2 Variables de Entorno Clave — backend/.env", 2))
    story.append(SP(1))
    story.append(cb(
"""# Base de Datos
DATABASE_URL=postgresql://tuisp:fenildimetil@postgres:5432/tuisp_db

# Redis
REDIS_URL=redis://redis:6379/0

# Seguridad
SECRET_KEY=docker-dev-secret-key-change-in-production

# Facturación
BILLING_BACKFILL_MAX_CYCLES=3   # Cuántos ciclos perdidos backfillea

# Mercado Pago
MP_SANDBOX=true
MP_ACCESS_TOKEN=APP_USR-...
MP_PUBLIC_KEY=APP_USR-...
MP_WEBHOOK_SECRET=              # Vacío = sin validación de firma (solo sandbox)
MP_RETURN_TOKEN_TTL_MINUTES=1500
APP_URL=http://localhost:3000
API_BASE_URL=http://localhost:8000

# CORS / Cookies
CORS_ORIGINS=http://localhost:3000,http://frontend:3000
COOKIE_SECURE=false

# Storage
STORAGE_BACKEND=local
STORAGE_LOCAL_PATH=/app/storage"""
    ))
    story.append(SP(1))

    env_data = [
        ["Variable", "Default", "Descripción"],
        ["DATABASE_URL", "postgres://...", "Conexión a PostgreSQL principal"],
        ["REDIS_URL", "redis://redis:6379/0", "Broker y backend de Celery"],
        ["SECRET_KEY", "(dev key)", "JWT signing + return token"],
        ["BILLING_BACKFILL_MAX_CYCLES", "3", "Límite de ciclos de backfill"],
        ["MP_SANDBOX", "true", "Activa modo sandbox de MP"],
        ["MP_RETURN_TOKEN_TTL_MINUTES", "1500", "TTL del return token (25h)"],
        ["COOKIE_SECURE", "false", "true solo con HTTPS/tunnel"],
        ["STORAGE_BACKEND", "local", "Backend de storage de archivos"],
    ]
    story.append(make_table(env_data, [4.5*cm, 3.5*cm, doc_width-8*cm]))
    story.append(SP(2))

    story.append(sh("2.3 Frontend — Next.js Rewrite", 2))
    story.append(SP(1))
    story.append(p("Next.js hace rewrite de <b>/api/:path*</b> → <b>{BACKEND_URL}/api/:path*</b>. "
                   "El browser <i>nunca</i> llama directamente al backend; todas las API calls son same-origin."))
    story.append(SP(1))
    story.append(cb(
"""# frontend/.env
BACKEND_URL=http://backend:8000   # URL interna Docker para Next.js rewrite

# next.config.ts (líneas 27-33)
async rewrites() {
  return [{ source: '/api/:path*', destination: process.env.BACKEND_URL + '/api/:path*' }]
}"""
    ))
    story.append(SP(1))
    story.append(p("⚠️ Para el tunnel Cloudflare, solo sobreescribir APP_URL, API_BASE_URL, "
                   "CORS_ORIGINS y COOKIE_SECURE — <b>nunca</b> las credenciales MP en el compose file.", 'note'))

    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────
    # SECTION 3: BILLING
    # ────────────────────────────────────────────────────────────
    story.append(sh("3. Sistema de Facturación", 1))
    story.append(SP(2))

    story.append(p("La facturación usa un ciclo mensual por cliente anclado a un <b>día de corte</b> configurable "
                   "(1 al 28). Existen dos modos: <b>prepago</b> (cobro por adelantado) y <b>postpago</b> (cobro al cierre del período)."))
    story.append(SP(2))

    story.append(sh("3.1 Visión General — BillingProfile", 2))
    story.append(SP(1))

    bp_data = [
        ["Campo", "Tipo", "Descripción"],
        ["billing_day", "int (1-28)", "Día de corte mensual del cliente"],
        ["billing_mode", "enum", "prepaid | postpaid"],
        ["invoice_advance_days", "int", "Días de antelación para generar factura (prepago)"],
        ["postpaid_issue_delay_days", "int", "Días de delay tras cierre para emitir (postpago)"],
        ["credit_balance", "decimal", "Saldo de crédito disponible del cliente"],
        ["grace_period_days", "int", "Días de gracia antes de marcar overdue"],
        ["auto_suspend", "bool", "Suspende cliente automáticamente si vence"],
        ["auto_suspend_delay_days", "int", "Días extra antes de suspender"],
    ]
    story.append(make_table(bp_data, [4*cm, 2.5*cm, doc_width-6.5*cm]))
    story.append(SP(2))

    story.append(sh("3.2 Prepago — Ciclo Completo", 2))
    story.append(SP(1))
    story.append(p("Ejemplo con <b>billing_day = 5</b> e <b>invoice_advance_days = 3</b>:"))
    story.append(SP(1))

    prepago_timeline = [
        ["Fecha", "Evento"],
        ["Abr 2 (corte-3)", "Scheduler genera factura para período May 5 → Jun 4"],
        ["Abr 5", "Período May 5 comienza; due_date = May 5"],
        ["May 2 (corte-3)", "Scheduler genera factura para período Jun 5 → Jul 4"],
        ["May 5", "Período Jun 5 comienza"],
    ]
    story.append(make_table(prepago_timeline, [5*cm, doc_width-5*cm]))
    story.append(SP(1))

    prepago_rules = [
        ["Regla", "Descripción"],
        ["Starter invoice", "Al activar 1ª suscripción sin historial → generate_starter_invoice (Celery). Cubre max(start_date, activated_at) hasta fin del período. due_date = issue_date."],
        ["Factura regular", "Scheduler diario: today == billing_day - invoice_advance_days. due_date = period_start."],
        ["Backfill", "Si el scheduler se detuvo: genera hasta BILLING_BACKFILL_MAX_CYCLES ciclos perdidos. Corre ANTES del scheduled del período actual."],
    ]
    story.append(make_table(prepago_rules, [3*cm, doc_width-3*cm]))
    story.append(SP(2))

    story.append(sh("3.3 Postpago — Ciclo Completo", 2))
    story.append(SP(1))
    story.append(p("Ejemplo con <b>billing_day = 1</b>:"))
    story.append(SP(1))

    postpago_timeline = [
        ["Fecha", "Evento"],
        ["Abr 1", "Inicia período Abr 1 → Abr 30"],
        ["Abr 30", "Cierra el período"],
        ["May 1 (billing_day)", "Scheduler genera factura para período cerrado Abr 1 → Abr 30"],
    ]
    story.append(make_table(postpago_timeline, [5*cm, doc_width-5*cm]))
    story.append(SP(1))

    postpago_rules = [
        ["Regla", "Descripción"],
        ["Sin starter invoice", "No genera factura al activarse. Espera al cierre del período."],
        ["Factura al cierre", "Se genera en billing_day para el período que acaba de cerrar."],
        ["Open-period guard", "Rechaza generar factura si period_end >= today (período aún no cerró)."],
        ["Backfill postpago", "Busca _first_billable_period_start para catch-up. Solo períodos con generate_on < target_date."],
        ["Prorrateo", "Si la suscripción se activó a mitad de ciclo, cobra solo los días usados."],
    ]
    story.append(make_table(postpago_rules, [3.5*cm, doc_width-3.5*cm]))
    story.append(SP(2))

    story.append(sh("3.4 Motor de Cobertura — BillingCoverageService", 2))
    story.append(SP(1))
    story.append(p("El núcleo que garantiza que <b>nunca se facturen dos veces los mismos días</b> para la misma fuente."))
    story.append(SP(1))

    algo_steps = [
        ["Paso", "Descripción"],
        ["1", "billable_start = max(start_date, local_date(activated_at))"],
        ["2", "billable_end = end_date si existe, sino infinito"],
        ["3", "last_covered_end = MAX(coverage_end) de ítems previos no-void de esta suscripción"],
        ["4", "from_date = max(billable_start, last_covered_end + 1d)"],
        ["5", "to_date = min(period_end, billable_end)"],
        ["6", "Si from_date > to_date → sin ítem (ya cubierto o sin uso en período)"],
        ["7", "Si cubre período completo → ítem completo (sin prorrateo)"],
        ["8", "Si cubre días parciales → ítem prorrateado"],
    ]
    story.append(make_table(algo_steps, [1.2*cm, doc_width-1.2*cm]))
    story.append(SP(1))
    story.append(p("<b>Fórmula de prorrateo:</b> precio_mensual × días_cobertura / días_del_ciclo  (redondeo ROUND_HALF_UP)", 'note'))
    story.append(SP(1))

    fuentes_data = [
        ["Fuente", "Descripción"],
        ["subscription", "Suscripciones activas, suspendidas y terminadas con end_date"],
        ["equipment_installment", "Cuotas de equipos financiados (1 por período, monto fijo)"],
    ]
    story.append(make_table(fuentes_data, [4*cm, doc_width-4*cm]))
    story.append(SP(2))

    story.append(sh("3.5 Crédito y Pagos", 2))
    story.append(SP(1))

    credit_data = [
        ["Método", "Comportamiento"],
        ["record_payment() — Path A (invoice_id presente)", "Pago directo a factura"],
        ["record_payment() — Path B (sin invoice_id)", "Pago anticipado → credit_balance"],
        ["auto_apply_credit_to_invoice()", "Consume crédito contra facturas pendientes (más antigua primero)"],
        ["void_payment()", "Anula pago. Revierte factura / resta credit_balance / restaura crédito según tipo"],
    ]
    story.append(make_table(credit_data, [7*cm, doc_width-7*cm]))
    story.append(SP(2))

    story.append(sh("3.6 Ciclo de Vida de una Factura", 2))
    story.append(SP(1))
    story.append(BillingFlowDiagram(width=doc_width))
    story.append(SP(1))
    story.append(p("Una factura puede transitlar: <b>draft → pending → partial → paid</b>, o tomar el camino "
                   "<b>overdue → suspended → paid / written_off</b>. Cualquier estado antes de <i>paid</i> puede anularse con <b>void</b>."))
    story.append(SP(2))

    story.append(sh("3.7 Celery Beat Schedule (horario Lima)", 2))
    story.append(SP(1))
    beat_data = [
        ["Hora", "Tarea Celery", "Descripción"],
        ["2:00 AM", "generate_daily_invoices", "Genera facturas scheduled + backfill para el día"],
        ["3:00 AM", "check_unbilled_subscriptions", "Alerta si hay clientes sin factura del ciclo actual"],
        ["6:00 AM", "check_overdue_invoices", "Marca overdue/suspended según grace_period y auto_suspend"],
        ["Cada hora", "expire_stale_gateway_transactions", "Limpia GTX expiradas + reencola pagos atascados"],
    ]
    story.append(make_table(beat_data, [2*cm, 5.5*cm, doc_width-7.5*cm]))
    story.append(SP(2))

    story.append(sh("3.8 Modelos de Datos — Facturación", 2))
    story.append(SP(1))
    models_data = [
        ["Tabla", "Propósito"],
        ["billing_profiles", "Configuración de facturación 1:1 por cliente"],
        ["billing_invoices", "Factura interna (CTA-NNNNNN) — qué debe el cliente"],
        ["billing_invoice_items", "Líneas de la factura (suscripción, cuota equipo, etc.)"],
        ["payments", "Pagos registrados (manual, gateway, crédito)"],
        ["equipment_financings", "Planes de financiamiento de equipos"],
    ]
    story.append(make_table(models_data, [4.5*cm, doc_width-4.5*cm]))

    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────
    # SECTION 4: MERCADO PAGO
    # ────────────────────────────────────────────────────────────
    story.append(sh("4. Mercado Pago", 1))
    story.append(SP(2))

    story.append(sh("4.1 Flujo End-to-End", 2))
    story.append(SP(1))
    story.append(MPFlowDiagram(width=doc_width))
    story.append(SP(1))

    flow_steps = [
        ["Paso", "Actor", "Acción"],
        ["1", "Frontend → Backend", "POST create-preference → crea preferencia en MP"],
        ["2", "Backend → MP", "MP retorna init_point (URL de checkout)"],
        ["3", "Frontend", "Redirect del browser a Checkout Pro de MP"],
        ["4", "Customer", "Realiza el pago en la plataforma de MP"],
        ["5", "MP → Frontend", "Browser redirect a /pago/resultado?ref=...&rt=..."],
        ["6", "Frontend → Backend", "POST reconcile-return (con return_token)"],
        ["7", "Backend → MP", "GET payment/{id} para verificar estado real"],
        ["8", "Backend", "Crea Payment interno, actualiza GTX e invoice"],
        ["9-10", "Frontend", "Polling GET status cada 2-3s hasta confirmación"],
        ["A", "MP → Backend", "Webhook POST con notificación de pago (camino alternativo)"],
        ["B-E", "Backend → Celery", "Encola process_mp_payment → reconcile → Payment"],
    ]
    story.append(make_table(flow_steps, [1.5*cm, 4*cm, doc_width-5.5*cm]))
    story.append(SP(2))

    story.append(sh("4.2 Fases del Pago — Frontend (useReducer)", 2))
    story.append(SP(1))

    phases_data = [
        ["Fase", "Descripción"],
        ["LOADING_URL", "Parseando parámetros de la URL (ref, rt, payment_id, etc.)"],
        ["RECONCILING", "Llamando a POST /public/finance/payments/gateway/reconcile-return"],
        ["RECONCILE_SUCCESS", "Reconciliación completada, inicia polling"],
        ["POLLING", "Polling de GET /public/finance/payments/gateway/status?ref=...&rt=..."],
        ["APPROVED", "Pago confirmado — muestra éxito, monto, ID"],
        ["REJECTED", "Pago rechazado — muestra botón para reintentar"],
        ["PENDING", "Pago pendiente (métodos offline, PagoEfectivo, etc.)"],
        ["EXPIRED", "Preferencia expiró"],
        ["ERROR", "Error de red o backend — muestra botón 'Verificar nuevamente'"],
    ]
    story.append(make_table(phases_data, [3.5*cm, doc_width-3.5*cm]))
    story.append(SP(1))

    polling_data = [
        ["Intervalo de tiempo", "Frecuencia de polling"],
        ["0 – 60 segundos", "Cada 2-3 segundos"],
        ["60 – 180 segundos", "Cada 5 segundos"],
        ["Después de 180 segundos", "Stop automático — muestra botón 'Verificar nuevamente'"],
    ]
    story.append(make_table(polling_data, [5*cm, doc_width-5*cm]))
    story.append(SP(1))
    story.append(p("⚠️ El botón 'Verificar nuevamente' llama a <b>reconcileAndPoll()</b> que primero dispara "
                   "reconcile-return (verificación activa contra MP API) y luego hace polling — "
                   "no solo hace polling pasivo.", 'note'))
    story.append(SP(2))

    story.append(sh("4.3 Endpoints de Mercado Pago", 2))
    story.append(SP(1))

    ep_data = [
        ["Nivel", "Método", "Ruta"],
        ["Admin (staff)", "POST", "/api/v1/admin/finance/payments/gateway/create-preference"],
        ["Admin (staff)", "POST", "/api/v1/admin/finance/payments/gateway/webhook  (sin auth)"],
        ["Admin (staff)", "GET", "/api/v1/admin/finance/payments/gateway/status/{id}"],
        ["Customer (auth)", "POST", "/api/v1/customer/finance/payments/gateway/create-preference"],
        ["Customer (auth)", "GET", "/api/v1/customer/finance/payments/gateway/status/{id}"],
        ["Public (return_token)", "POST", "/api/v1/public/finance/payments/gateway/reconcile-return"],
        ["Public (return_token)", "GET", "/api/v1/public/finance/payments/gateway/status?ref=...&rt=..."],
    ]
    story.append(make_table(ep_data, [3.5*cm, 1.5*cm, doc_width-5*cm]))
    story.append(SP(2))

    story.append(sh("4.4 GatewayService — Métodos Principales", 2))
    story.append(SP(1))

    gw_data = [
        ["Método", "Línea", "Rol"],
        ["create_preference()", "268", "Crea preference en MP, persiste GTX. Reutiliza GTX pendiente (anti doble-clic)."],
        ["reconcile_by_ref()", "565", "Reconciliación completa por external_reference (return del browser)."],
        ["reconcile_mp_payment()", "1229", "Master reconciliation: resuelve GTX por mp_payment_id, despacha a branch handler."],
        ["_reconcile_approved()", "1450", "Crea Payment interno, actualiza invoice, emite SUNAT. Aplica overpayment como crédito."],
        ["_reconcile_rejected()", "1672", "Actualiza GTX a rejected."],
        ["_reconcile_pending()", "1714", "Actualiza attempt, mantiene GTX en processing."],
        ["_reconcile_refunded()", "1739", "Anula Payment, marca GTX refunded."],
        ["verify_webhook_signature()", "1003", "HMAC-SHA256 + anti-replay con x-request-id."],
        ["persist_webhook_event()", "1089", "Guarda WebhookEvent (siempre, incluso si firma inválida)."],
        ["get_safe_status_by_ref()", "859", "Status seguro para polling público con validación de return_token."],
    ]
    story.append(make_table(gw_data, [4.5*cm, 1.5*cm, doc_width-6*cm]))
    story.append(SP(2))

    story.append(sh("4.5 Return Token (JWT)", 2))
    story.append(SP(1))
    story.append(p("El <b>return_token</b> es un JWT firmado con SECRET_KEY que permite que la página pública "
                   "reconcilie y haga polling <i>sin cookies de auth</i>."))
    story.append(SP(1))
    story.append(cb(
"""{
  "ref": "TUISP-123-ABCDEF12",
  "invoice_id": 123,
  "customer_id": 77,
  "purpose": "mp_return",
  "exp": <timestamp>
}"""
    ))
    story.append(SP(1))

    jwt_data = [
        ["Propiedad", "Valor / Comportamiento"],
        ["Algoritmo", "HS256 firmado con SECRET_KEY"],
        ["TTL", "MP_RETURN_TOKEN_TTL_MINUTES (default 1500 = 25h)"],
        ["Validación", "Firma JWT + claims (purpose, ref) + sha256(rt) vs return_token_hash"],
        ["PII expuesta", "Ninguna — sin nombres, DNI, email, teléfono, montos"],
        ["Scope", "Solo permite leer/reconciliar UNA transacción"],
    ]
    story.append(make_table(jwt_data, [3.5*cm, doc_width-3.5*cm]))
    story.append(SP(2))

    story.append(sh("4.6 Webhooks", 2))
    story.append(SP(1))

    wh_data = [
        ["Paso", "Descripción"],
        ["1. Validar firma", "HMAC-SHA256 (x-signature + x-request-id + data.id). Si MP_WEBHOOK_SECRET vacío → se saltea (solo sandbox)."],
        ["2. Persistir WebhookEvent", "SIEMPRE se guarda, incluso si la firma es inválida."],
        ["3. Encolar Celery", "process_mp_payment(mp_payment_id, event_id)"],
        ["4. Responder 200 OK", "Inmediatamente — MP espera respuesta rápida."],
    ]
    story.append(make_table(wh_data, [2.5*cm, doc_width-2.5*cm]))
    story.append(SP(1))

    celery_tasks_data = [
        ["Task", "Rol"],
        ["process_mp_payment", "Fetch MP payment status → reconcile_mp_payment()"],
        ["process_mp_merchant_order", "Extrae payment IDs de merchant order → reencola process_mp_payment"],
        ["process_mp_chargeback", "Anula Payment interno, actualiza GTX a refunded"],
        ["expire_stale_gateway_transactions", "(Cada hora) Reencola GTX atascados + marca expired los sin pago"],
    ]
    story.append(make_table(celery_tasks_data, [5.5*cm, doc_width-5.5*cm]))
    story.append(SP(2))

    story.append(sh("4.7 Concurrencia y Bloqueos (SELECT FOR UPDATE NOWAIT)", 2))
    story.append(SP(1))
    story.append(p("Se usa <b>SELECT ... FOR UPDATE NOWAIT</b> en PostgreSQL para evitar condiciones de carrera:"))
    story.append(SP(1))

    lock_data = [
        ["Repositorio", "Método", "Bloquea"],
        ["GatewayRepository", "get_by_mp_payment_id_nowait()", "GTX por mp_payment_id"],
        ["GatewayRepository", "get_by_external_ref_nowait()", "GTX por external_ref"],
        ["GatewayRepository", "get_open_by_invoice_id_nowait()", "GTX abierta por invoice"],
        ["BillingInvoiceRepository", "get_by_id_for_update()", "Factura (reconciliación de pago)"],
        ["BillingProfileRepository", "get_by_customer_id_for_update()", "Perfil de facturación (crédito)"],
        ["PaymentRepository", "get_non_voided_mp_payment_by_reference()", "Pago por mp_payment_id"],
        ["GatewayPaymentAttemptRepository", "get_by_mp_payment_id_nowait()", "Attempt por mp_payment_id"],
    ]
    story.append(make_table(lock_data, [5*cm, 5.5*cm, doc_width-10.5*cm]))
    story.append(SP(1))
    story.append(p("⚠️ <b>Crítico:</b> Todos los modelos que participan en FOR UPDATE deben tener relaciones con "
                   "<b>lazy=\"selectin\"</b> (NO lazy=\"joined\"). El lazy=\"joined\" causa LEFT OUTER JOIN que PostgreSQL "
                   "rechaza. Ver sección Troubleshooting 6.1.", 'note'))
    story.append(SP(2))

    story.append(sh("4.8 Modelos de Datos — Gateway", 2))
    story.append(SP(1))

    gw_models = [
        ["Tabla", "Propósito"],
        ["gateway_transactions", "Buffer entre MP y pagos internos. Una por checkout flow."],
        ["gateway_payment_attempts", "Cada intento de pago de MP (idempotencia por mp_payment_id)."],
        ["webhook_events", "Log inmutable de cada webhook recibido, con estado de procesamiento."],
    ]
    story.append(make_table(gw_models, [4.5*cm, doc_width-4.5*cm]))
    story.append(SP(1))

    gtx_states = [
        ["Entidad", "Estados"],
        ["GatewayTransaction", "pending → processing → approved / rejected / expired / refunded"],
        ["GatewayPaymentAttempt", "Idempotencia por mp_payment_id UNIQUE. processed = True cuando aplicado."],
    ]
    story.append(make_table(gtx_states, [4*cm, doc_width-4*cm]))
    story.append(SP(1))

    gtx_fields = [
        ["Campo GatewayTransaction", "Descripción"],
        ["mp_preference_id", "ID de la preferencia en MP"],
        ["mp_payment_id", "ID del pago en MP (una vez confirmado)"],
        ["mp_external_ref", "Referencia única propia (TUISP-{customer_id}-{uuid_hex})"],
        ["return_token_hash", "SHA-256 del return token (opcional, para revocación)"],
        ["processed", "True cuando al menos un pago fue aplicado"],
    ]
    story.append(make_table(gtx_fields, [4.5*cm, doc_width-4.5*cm]))

    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────
    # SECTION 5: COMMAND CHEAT SHEET
    # ────────────────────────────────────────────────────────────
    story.append(sh("5. Command Cheat Sheet", 1))
    story.append(SP(2))

    story.append(sh("5.1 Stack", 2))
    story.append(SP(1))
    story.append(cb(
"""# Levantar stack estándar
docker compose up --build

# Con Cloudflare Tunnel
docker compose -f docker-compose.yml -f docker-compose.guillermito.yml up --build

# Reconstruir servicio específico
docker compose up --build backend
docker compose up --build frontend

# Ver logs
docker compose logs -f backend
docker compose logs -f celery-worker
docker compose logs -f celery-beat

# Logs con grep
docker compose logs backend --tail=100 | grep -i "reconcile|approved|error"
docker compose logs celery-worker --tail=100 | grep -i "payment"

# Bajar todo
docker compose down
docker compose down -v   # + borrar volúmenes (reset total)"""
    ))
    story.append(SP(2))

    story.append(sh("5.2 Backend — Dentro del Contenedor", 2))
    story.append(SP(1))
    story.append(cb(
"""# Shell en el backend
docker compose exec backend bash

# Migraciones Alembic
docker compose exec backend alembic upgrade head
docker compose exec backend alembic revision --autogenerate -m "description"
docker compose exec backend alembic downgrade -1

# Tests
docker compose exec backend pytest tests/unit/ -q
docker compose exec backend pytest tests/unit/test_gateway_service.py -q
docker compose exec backend pytest tests/unit/test_billing_engine.py -q
docker compose exec backend pytest tests/unit/test_coverage_service.py -q
docker compose exec backend pytest tests/integration/ -q
docker compose exec backend pytest tests/e2e/ -q

# Lint + typecheck
docker compose exec backend ruff check .
docker compose exec backend mypy app"""
    ))
    story.append(SP(2))

    story.append(sh("5.3 Frontend — Dentro del Contenedor", 2))
    story.append(SP(1))
    story.append(cb(
"""# Shell en el frontend
docker compose exec frontend bash

# Tests
docker compose exec frontend npx vitest run
docker compose exec frontend npx vitest run src/features/finance/components/

# Lint + typecheck
docker compose exec frontend npm run lint
docker compose exec frontend npx tsc --noEmit"""
    ))
    story.append(SP(2))

    story.append(sh("5.4 Base de Datos", 2))
    story.append(SP(1))
    story.append(cb(
"""# psql
docker compose exec postgres psql -U tuisp -d tuisp_db

# Facturas recientes
docker compose exec postgres psql -U tuisp -d tuisp_db -c "
  SELECT id, invoice_number, customer_id, payment_status, total, generation_reason
  FROM billing_invoices ORDER BY id DESC LIMIT 10;"

# GTX recientes
docker compose exec postgres psql -U tuisp -d tuisp_db -c "
  SELECT id, customer_id, invoice_id, status, processed, mp_payment_id
  FROM gateway_transactions ORDER BY id DESC LIMIT 10;"

# Attempts recientes
docker compose exec postgres psql -U tuisp -d tuisp_db -c "
  SELECT id, gateway_transaction_id, mp_payment_id, mp_status, processed, approved_amount
  FROM gateway_payment_attempts ORDER BY id DESC LIMIT 10;"

# Webhook events
docker compose exec postgres psql -U tuisp -d tuisp_db -c "
  SELECT id, source, event_type, external_id, signature_valid, processing_status
  FROM webhook_events ORDER BY id DESC LIMIT 10;" """
    ))
    story.append(SP(2))

    story.append(sh("5.5 Redis / Celery / Flower", 2))
    story.append(SP(1))
    story.append(cb(
"""# Flower dashboard
open http://localhost:5555

# Redis CLI
docker compose exec redis redis-cli
docker compose exec redis redis-cli LLEN celery
docker compose exec redis redis-cli KEYS "*"

# Correr tasks manualmente
docker compose exec backend celery -A app.core.celery_app call \
  app.tasks.billing_tasks.generate_daily_invoices

docker compose exec backend celery -A app.core.celery_app call \
  app.tasks.billing_tasks.check_overdue_invoices"""
    ))
    story.append(SP(2))

    story.append(sh("5.6 Referencia Rápida — ¿Qué Comando Corro Cuando...?", 2))
    story.append(SP(1))

    cmd_ref = [
        ["Situación", "Comando"],
        ["Levantar todo por primera vez", "docker compose up --build"],
        ["Levantar con tunnel", "docker compose -f docker-compose.yml -f docker-compose.guillermito.yml up --build"],
        ["Reconstruir solo backend", "docker compose up --build backend"],
        ["Ver logs backend en vivo", "docker compose logs -f backend"],
        ["Buscar errores MP en logs", "docker compose logs backend --tail=100 | grep -i \"mercado|reconcile|error\""],
        ["Correr todos los tests backend", "docker compose exec backend pytest tests/ -q"],
        ["Correr tests de gateway", "docker compose exec backend pytest tests/unit/test_gateway_service.py -q"],
        ["Lint backend", "docker compose exec backend ruff check ."],
        ["Typecheck backend", "docker compose exec backend mypy app"],
        ["Correr todos los tests frontend", "docker compose exec frontend npx vitest run"],
        ["Typecheck frontend", "docker compose exec frontend npx tsc --noEmit"],
        ["Ver facturas recientes", "psql: SELECT * FROM billing_invoices ORDER BY id DESC LIMIT 10"],
        ["Ver GTXs recientes", "psql: SELECT id, status, processed, mp_payment_id FROM gateway_transactions ORDER BY id DESC LIMIT 10"],
        ["Generar facturas manualmente", "celery call app.tasks.billing_tasks.generate_daily_invoices"],
        ["Ver Flower", "Abrir http://localhost:5555"],
        ["Resetear todo", "docker compose down -v && docker compose up --build"],
    ]
    story.append(make_table(cmd_ref, [5.5*cm, doc_width-5.5*cm]))

    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────
    # SECTION 6: TROUBLESHOOTING
    # ────────────────────────────────────────────────────────────
    story.append(sh("6. Troubleshooting", 1))
    story.append(SP(2))

    # 6.1
    story.append(sh("6.1 FOR UPDATE cannot be applied to the nullable side of an outer join", 2))
    story.append(SP(1))
    story.append(p("<b>Síntoma:</b> El backend loguea DBAPIError o FeatureNotSupportedError al intentar "
                   "reconciliar un pago de MP, y el pago nunca se marca como approved."))
    story.append(p("<b>Causa:</b> Modelos SQLAlchemy con lazy=\"joined\" en relaciones causan un LEFT OUTER JOIN. "
                   "PostgreSQL rechaza FOR UPDATE NOWAIT sobre el lado nullable de un outer join."))
    story.append(SP(1))
    story.append(p("<b>Archivos corregidos:</b>"))
    fix_data = [
        ["Archivo", "Relación", "Fix"],
        ["models/gateway_transaction.py:258", "customer", "lazy='joined' → lazy='selectin'"],
        ["models/billing_invoice.py:166", "customer", "lazy='joined' → lazy='selectin'"],
        ["models/billing_profile.py:146", "customer", "lazy='joined' → lazy='selectin'"],
        ["models/payment.py:179", "customer", "lazy='joined' → lazy='selectin'"],
        ["models/payment.py:194", "recorder", "lazy='joined' → lazy='selectin'"],
        ["models/equipment_financing.py:143-144", "customer, product", "lazy='joined' → lazy='selectin'"],
    ]
    story.append(make_table(fix_data, [5.5*cm, 2.5*cm, doc_width-8*cm]))
    story.append(SP(1))
    story.append(cb(
"""# Verificar: no debe quedar ningún lazy="joined" en finance/models/
grep -rn 'lazy="joined"' backend/app/modules/finance/models/
# Debe dar vacío"""
    ))
    story.append(SP(2))

    # 6.2
    story.append(sh("6.2 NameResolutionError: Failed to resolve 'api.mercadopago.com'", 2))
    story.append(SP(1))
    story.append(p("<b>Síntoma:</b> El backend no puede crear preferencias de MP."))
    story.append(p("<b>Causa:</b> Docker usaba el DNS del host (192.168.137.1) inalcanzable desde el contenedor."))
    story.append(p("<b>Solución:</b> Agregar dns: [\"1.1.1.1\", \"8.8.8.8\"] a backend y celery-worker en docker-compose.yml."))
    story.append(cb(
"""# Verificar DNS
docker compose exec backend python -c "
  import socket; print(socket.getaddrinfo('api.mercadopago.com', 443))" """
    ))
    story.append(SP(2))

    # 6.3
    story.append(sh("6.3 El Botón 'Verificar Nuevamente' No Resuelve el Pago", 2))
    story.append(SP(1))
    story.append(p("<b>Síntoma:</b> Usuario hace clic pero sigue viendo 'pendiente' indefinidamente."))
    story.append(p("<b>Causa corregida:</b> El handler original solo llamaba startPolling() (lectura pasiva de DB). "
                   "Ahora handleVerifyAgain llama a <b>reconcileAndPoll()</b> que primero dispara "
                   "POST reconcile-return (verificación activa contra MP API) y luego hace polling."))
    story.append(SP(2))

    # 6.4
    story.append(sh("6.4 Webhooks No Llegan", 2))
    story.append(SP(1))
    wh_issues = [
        ["Causa", "Diagnóstico / Solución"],
        ["API_BASE_URL no alcanzable desde internet", "MP necesita llegar a {API_BASE_URL}/webhook. En localhost sin tunnel, los webhooks nunca llegarán."],
        ["MP_WEBHOOK_SECRET configurado pero validación falla", "Si tiene valor, el backend valida HMAC-SHA256. Con MP_WEBHOOK_SECRET vacío se saltea la validación."],
        ["Webhook llegó pero no fue procesado", "Verificar tabla webhook_events con la query de diagnóstico."],
    ]
    story.append(make_table(wh_issues, [5*cm, doc_width-5*cm]))
    story.append(SP(1))
    story.append(cb(
"""docker compose exec postgres psql -U tuisp -d tuisp_db -c "
  SELECT id, event_type, external_id, signature_valid, processing_status, received_at
  FROM webhook_events ORDER BY id DESC LIMIT 10;" """))
    story.append(SP(2))

    # 6.5
    story.append(sh("6.5 El Pago Se Crea en MP pero No Se Registra en el CRM", 2))
    story.append(SP(1))
    story.append(cb(
"""# 1. Ver GTX — ¿tiene mp_payment_id? ¿está approved?
docker compose exec postgres psql -U tuisp -d tuisp_db -c "
  SELECT id, invoice_id, status, processed, mp_payment_id, mp_external_ref, last_reconcile_error
  FROM gateway_transactions ORDER BY id DESC LIMIT 5;"

# 2. Ver attempts — ¿se creó el attempt para ese mp_payment_id?
docker compose exec postgres psql -U tuisp -d tuisp_db -c "
  SELECT id, gateway_transaction_id, mp_payment_id, mp_status, processed, approved_amount, error_message
  FROM gateway_payment_attempts ORDER BY id DESC LIMIT 10;"

# 3. Ver logs del worker
docker compose logs celery-worker --tail=50 | grep -i "payment|error|reconcile" """
    ))
    story.append(SP(2))

    # 6.6
    story.append(sh("6.6 La Factura No Se Genera Automáticamente", 2))
    story.append(SP(1))
    story.append(cb(
"""# Ver estado de Celery Beat
docker compose logs celery-beat --tail=20

# Ver si el scheduler corrió
docker compose logs celery-worker --tail=50 | grep "generate_daily_invoices"

# Correr manualmente
docker compose exec backend celery -A app.core.celery_app call \
  app.tasks.billing_tasks.generate_daily_invoices

# Verificar que el cliente tenga BillingProfile
docker compose exec postgres psql -U tuisp -d tuisp_db -c "
  SELECT customer_id, billing_day, billing_mode, invoice_advance_days FROM billing_profiles;"

# Verificar suscripciones activas
docker compose exec postgres psql -U tuisp -d tuisp_db -c "
  SELECT id, customer_id, status, start_date, activated_at, end_date
  FROM subscriptions WHERE status IN ('active', 'suspended');" """
    ))
    story.append(SP(2))

    # 6.7
    story.append(sh("6.7 Error: Cannot Generate Postpaid Invoice for an Open Billing Period", 2))
    story.append(SP(1))
    story.append(p("<b>Síntoma:</b> Al intentar generar factura manual para cliente postpago del período actual."))
    story.append(p("<b>Causa:</b> Postpago solo genera facturas de períodos CERRADOS. Si period_end >= today, el período está abierto y se rechaza."))
    story.append(p("<b>Solución:</b> Esperar al día de corte o generar para un período anterior ya cerrado."))
    story.append(SP(2))

    # 6.8
    story.append(sh("6.8 Tunnel Cloudflare — El Frontend No Llega al Backend", 2))
    story.append(SP(1))
    story.append(cb(
"""# ¿Next.js rewrite funciona?
docker compose exec frontend curl -s http://backend:8000/health

# ¿El tunnel resuelve?
curl -s https://api.guillermo.pe/health
curl -s https://app.guillermo.pe

# Verificar CORS
docker compose exec backend python -c \
  "from app.core.config import settings; print(settings.CORS_ORIGINS)" """
    ))
    story.append(SP(1))
    story.append(p("📌 <b>Regla:</b> Para tunnel, el browser llama a app.guillermo.pe/api/v1/..., "
                   "Next.js reescribe a http://backend:8000/api/v1/... (comunicación interna Docker). "
                   "El backend no necesita ser accesible desde el browser directamente.", 'note'))

    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────
    # SECTION 7: KEY FILES
    # ────────────────────────────────────────────────────────────
    story.append(sh("7. Archivos Clave", 1))
    story.append(SP(2))

    story.append(sh("7.1 Facturación — Backend", 2))
    story.append(SP(1))
    billing_files = [
        ["Archivo", "Rol"],
        ["billing_engine.py", "Orquestador batch (scheduler diario + backfill)"],
        ["billing_coverage_service.py", "Motor de cobertura: intervalos facturables, no-solape, prorrateo"],
        ["invoice_service.py", "CRUD de facturas, generación single-customer, void"],
        ["payment_service.py", "Pagos, crédito, auto-apply, void"],
        ["billing_profile_service.py", "CRUD de perfiles de facturación"],
        ["models/billing_invoice.py", "Modelo BillingInvoice + BillingInvoiceItem"],
        ["models/billing_profile.py", "Modelo BillingProfile"],
        ["enums.py", "PaymentStatus, PaymentMethod, ChargeType, etc."],
        ["tasks/billing_tasks.py", "Celery tasks: generate_daily_invoices, generate_starter_invoice, check_overdue, check_unbilled"],
    ]
    story.append(make_table(billing_files, [5.5*cm, doc_width-5.5*cm]))
    story.append(SP(2))

    story.append(sh("7.2 Mercado Pago — Backend", 2))
    story.append(SP(1))
    mp_files = [
        ["Archivo", "Rol"],
        ["services/gateway_service.py", "Servicio central MP (~1856 líneas)"],
        ["models/gateway_transaction.py", "Modelo GatewayTransaction"],
        ["models/gateway_payment_attempt.py", "Modelo GatewayPaymentAttempt"],
        ["models/webhook_event.py", "Modelo WebhookEvent"],
        ["repositories/gateway_repo.py", "GatewayRepository + WebhookEventRepository (FOR UPDATE NOWAIT)"],
        ["repositories/gateway_payment_attempt_repo.py", "GatewayPaymentAttemptRepository"],
        ["api/v1/public/finance.py", "Endpoints públicos (reconcile-return, status polling)"],
        ["api/v1/customer/finance.py", "Endpoints customer para MP"],
        ["modules/finance/router.py", "Endpoints admin gateway (preference, webhook)"],
        ["tasks/gateway_tasks.py", "Celery tasks: process_mp_payment, expire_stale, chargeback"],
        ["core/config.py:157-196", "Settings de MP (validación de producción)"],
    ]
    story.append(make_table(mp_files, [5.5*cm, doc_width-5.5*cm]))
    story.append(SP(2))

    story.append(sh("7.3 Frontend", 2))
    story.append(SP(1))
    fe_files = [
        ["Archivo", "Rol"],
        ["components/MercadoPagoButton.tsx", "Botón de pago MP"],
        ["hooks/usePaymentGateway.ts", "Hook de flujo de pago"],
        ["features/finance/api.ts", "API clients (admin, customer, public)"],
        ["features/finance/types.ts", "TypeScript types para gateway"],
        ["app/pago/resultado/page.tsx", "Página pública de resultado de pago"],
        ["app/customer/pago/resultado/page.tsx", "Página de resultado portal cliente"],
        ["middleware.ts", "Middleware de rutas (públicas vs autenticadas)"],
        ["next.config.ts:27-33", "Rewrite /api/* → backend"],
    ]
    story.append(make_table(fe_files, [5.5*cm, doc_width-5.5*cm]))
    story.append(SP(2))

    story.append(sh("7.4 Docker / Config", 2))
    story.append(SP(1))
    docker_files = [
        ["Archivo", "Rol"],
        ["docker-compose.yml", "Stack principal (8 servicios)"],
        ["docker-compose.guillermito.yml", "Override para tunnel Cloudflare"],
        ["backend/.env", "Variables de entorno reales (NO commitear)"],
        ["backend/.env.example", "Template documentado"],
        ["backend/app/core/config.py", "Pydantic Settings (todas las vars con validación)"],
        ["backend/app/core/celery_app.py", "Celery config: queues, beat schedule, task routing"],
    ]
    story.append(make_table(docker_files, [5.5*cm, doc_width-5.5*cm]))
    story.append(SP(3))

    # Footer note
    story.append(hr())
    story.append(SP(1))
    story.append(p("TUISP Platform Guide — Versión 1.0 — Actualizado 2026-05-06 — Clasificación: Confidencial / Uso Interno", 'body_small'))
    story.append(p("Este documento cubre el funcionamiento actual de los subsistemas de Facturación y Pagos con Mercado Pago. "
                   "Consultar al equipo de desarrollo ante cualquier discrepancia.", 'italic'))

    return story


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

def main():
    styles = make_styles()

    doc = SimpleDocTemplate(
        OUTPUT_PATH,
        pagesize=A4,
        leftMargin=2*cm,
        rightMargin=2*cm,
        topMargin=2.5*cm,
        bottomMargin=1.5*cm,
        title="TUISP Platform Guide",
        author="TUISP Engineering",
        subject="Documentación Técnica — Facturación y Mercado Pago",
    )

    doc_width = A4[0] - 4*cm  # usable width

    story = build_story(styles, doc_width)

    doc.build(
        story,
        onFirstPage=lambda c, d: on_page(c, d, styles),
        onLaterPages=lambda c, d: on_page(c, d, styles),
    )
    print(f"PDF generated: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
