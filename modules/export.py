"""
BlueprintAI – Export Utilities
================================
Handles export of startup blueprints to PDF, DOCX, and TXT formats.
Uses reportlab for PDF and python-docx for Word documents.
"""
import os
import io
import json
import logging
import re
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)


def clean_markdown(text: str) -> str:
    """Strip markdown syntax for plain-text export."""
    text = re.sub(r"#{1,6}\s*", "", text)  # headers
    text = re.sub(r"\*{1,3}(.*?)\*{1,3}", r"\1", text)  # bold/italic
    text = re.sub(r"`{1,3}(.*?)`{1,3}", r"\1", text, flags=re.DOTALL)  # code
    text = re.sub(r"^\s*[-*+]\s+", "• ", text, flags=re.MULTILINE)  # bullets
    text = re.sub(r"^\s*>\s*", "", text, flags=re.MULTILINE)  # blockquotes
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)  # links
    text = re.sub(r"---+", "─" * 60, text)  # hr
    return text.strip()


def export_to_pdf(content: str, title: str = "Startup Blueprint") -> Optional[bytes]:
    """
    Export content to PDF using reportlab.
    
    Args:
        content: Markdown or plain text content
        title: Document title
        
    Returns:
        PDF bytes or None if reportlab is not available
    """
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.lib import colors
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle
        )
        from reportlab.lib.enums import TA_LEFT, TA_CENTER

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=2 * cm,
            leftMargin=2 * cm,
            topMargin=2.5 * cm,
            bottomMargin=2.5 * cm,
        )

        styles = getSampleStyleSheet()
        accent = colors.HexColor("#3b82f6")
        dark = colors.HexColor("#1e293b")

        # Custom styles
        title_style = ParagraphStyle(
            "BlueprintTitle",
            parent=styles["Heading1"],
            fontSize=22,
            textColor=accent,
            spaceAfter=6,
            alignment=TA_CENTER,
            fontName="Helvetica-Bold",
        )
        subtitle_style = ParagraphStyle(
            "BlueprintSubtitle",
            parent=styles["Normal"],
            fontSize=10,
            textColor=colors.grey,
            spaceAfter=16,
            alignment=TA_CENTER,
        )
        h1_style = ParagraphStyle(
            "BH1", parent=styles["Heading1"],
            fontSize=14, textColor=accent, spaceBefore=14, spaceAfter=4,
            fontName="Helvetica-Bold",
        )
        h2_style = ParagraphStyle(
            "BH2", parent=styles["Heading2"],
            fontSize=12, textColor=dark, spaceBefore=10, spaceAfter=3,
            fontName="Helvetica-Bold",
        )
        body_style = ParagraphStyle(
            "BBody", parent=styles["Normal"],
            fontSize=10, leading=16, textColor=dark, spaceAfter=4,
        )
        bullet_style = ParagraphStyle(
            "BBullet", parent=body_style,
            leftIndent=12, bulletIndent=0, spaceAfter=2,
        )

        story = []

        # Header
        story.append(Spacer(1, 0.3 * cm))
        story.append(Paragraph("🚀 BlueprintAI", title_style))
        story.append(Paragraph(title, subtitle_style))
        story.append(Paragraph(
            f"Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')} | Powered by IBM Granite",
            subtitle_style,
        ))
        story.append(HRFlowable(width="100%", thickness=2, color=accent, spaceAfter=12))

        # Parse content
        lines = content.split("\n")
        for line in lines:
            line = line.rstrip()
            if not line:
                story.append(Spacer(1, 0.2 * cm))
                continue
            if line.startswith("## ") or line.startswith("# "):
                txt = re.sub(r"^#{1,2}\s*", "", line)
                story.append(Paragraph(txt, h1_style))
            elif line.startswith("### "):
                txt = re.sub(r"^###\s*", "", line)
                story.append(Paragraph(txt, h2_style))
            elif line.startswith(("- ", "• ", "* ")):
                txt = re.sub(r"^[-•*]\s*", "• ", line)
                txt = re.sub(r"\*{1,3}(.*?)\*{1,3}", r"<b>\1</b>", txt)
                story.append(Paragraph(txt, bullet_style))
            elif line.startswith("---"):
                story.append(HRFlowable(width="100%", thickness=0.5, color=colors.lightgrey, spaceAfter=4))
            elif line.startswith("> "):
                txt = line[2:]
                txt = re.sub(r"\*{1,3}(.*?)\*{1,3}", r"<b>\1</b>", txt)
                callout = ParagraphStyle(
                    "Callout", parent=body_style,
                    leftIndent=12, borderPadding=6,
                    backColor=colors.HexColor("#eff6ff"),
                    borderColor=accent, borderWidth=1, borderRadius=4,
                )
                story.append(Paragraph(f"💡 {txt}", callout))
            else:
                txt = re.sub(r"\*{1,3}(.*?)\*{1,3}", r"<b>\1</b>", line)
                story.append(Paragraph(txt, body_style))

        # Footer
        story.append(Spacer(1, 1 * cm))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.lightgrey))
        story.append(Paragraph(
            "Generated by BlueprintAI | Powered by IBM watsonx.ai & IBM Granite",
            subtitle_style,
        ))

        doc.build(story)
        return buffer.getvalue()

    except ImportError:
        logger.error("reportlab not installed. Run: pip install reportlab")
        return None
    except Exception as e:
        logger.error(f"PDF export error: {e}")
        return None


def export_to_docx(content: str, title: str = "Startup Blueprint") -> Optional[bytes]:
    """
    Export content to DOCX using python-docx.
    
    Args:
        content: Markdown or plain text content
        title: Document title
        
    Returns:
        DOCX bytes or None if python-docx is not available
    """
    try:
        from docx import Document
        from docx.shared import Pt, RGBColor, Inches
        from docx.enum.text import WD_ALIGN_PARAGRAPH

        doc = Document()

        # Page margins
        for section in doc.sections:
            section.top_margin = Inches(1)
            section.bottom_margin = Inches(1)
            section.left_margin = Inches(1.2)
            section.right_margin = Inches(1.2)

        # Document title
        title_para = doc.add_heading(f"🚀 BlueprintAI — {title}", level=0)
        title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        subtitle = doc.add_paragraph(
            f"Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')} | Powered by IBM Granite"
        )
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        subtitle.runs[0].font.size = Pt(10)
        subtitle.runs[0].font.color.rgb = RGBColor(0x57, 0x60, 0x6a)

        doc.add_paragraph()

        # Parse and add content
        lines = content.split("\n")
        for line in lines:
            line = line.rstrip()
            if not line:
                doc.add_paragraph()
                continue

            if line.startswith("# ") or line.startswith("## "):
                txt = re.sub(r"^#{1,2}\s*", "", line)
                h = doc.add_heading(txt, level=1)
                h.runs[0].font.color.rgb = RGBColor(0x3b, 0x82, 0xf6)
            elif line.startswith("### "):
                txt = re.sub(r"^###\s*", "", line)
                doc.add_heading(txt, level=2)
            elif line.startswith(("- ", "• ", "* ")):
                txt = re.sub(r"^[-•*]\s*", "", line)
                p = doc.add_paragraph(style="List Bullet")
                _add_formatted_run(p, txt)
            elif line.startswith("> "):
                txt = line[2:]
                p = doc.add_paragraph(f"💡 {txt}")
                p.paragraph_format.left_indent = Inches(0.3)
                for run in p.runs:
                    run.font.italic = True
                    run.font.color.rgb = RGBColor(0x3b, 0x82, 0xf6)
            else:
                p = doc.add_paragraph()
                _add_formatted_run(p, line)

        # Footer
        doc.add_paragraph()
        footer = doc.add_paragraph(
            "Generated by BlueprintAI | Powered by IBM watsonx.ai & IBM Granite"
        )
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer.runs[0].font.size = Pt(9)
        footer.runs[0].font.color.rgb = RGBColor(0x57, 0x60, 0x6a)

        buffer = io.BytesIO()
        doc.save(buffer)
        return buffer.getvalue()

    except ImportError:
        logger.error("python-docx not installed. Run: pip install python-docx")
        return None
    except Exception as e:
        logger.error(f"DOCX export error: {e}")
        return None


def _add_formatted_run(paragraph, text: str):
    """Add text to a paragraph, applying bold to **..** patterns."""
    parts = re.split(r"(\*{1,2}[^*]+\*{1,2})", text)
    for part in parts:
        if re.match(r"\*{1,2}(.+?)\*{1,2}", part):
            clean = re.sub(r"\*", "", part)
            run = paragraph.add_run(clean)
            run.bold = True
        else:
            paragraph.add_run(part)


def export_chat_to_txt(messages: list) -> bytes:
    """Export chat history to a plain-text file."""
    lines = [
        "BlueprintAI – Conversation Export",
        f"Exported on: {datetime.now().strftime('%B %d, %Y at %H:%M')}",
        "Powered by IBM watsonx.ai & IBM Granite",
        "=" * 60,
        "",
    ]
    for msg in messages:
        role = "You" if msg.get("role") == "user" else "Blueprint AI"
        content = clean_markdown(msg.get("content", ""))
        lines.append(f"[{role}]")
        lines.append(content)
        lines.append("")

    return "\n".join(lines).encode("utf-8")
