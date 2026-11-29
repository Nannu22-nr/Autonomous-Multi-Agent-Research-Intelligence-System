from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer


def markdown_to_pdf_bytes(markdown_text: str) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=42,
        leftMargin=42,
        topMargin=48,
        bottomMargin=48,
    )
    styles = getSampleStyleSheet()
    story = []
    for raw_line in markdown_text.splitlines():
        line = raw_line.strip()
        if not line:
            story.append(Spacer(1, 7))
            continue
        if line.startswith("# "):
            style = styles["Title"]
            text = line[2:]
        elif line.startswith("## "):
            style = styles["Heading2"]
            text = line[3:]
        elif line.startswith("### "):
            style = styles["Heading3"]
            text = line[4:]
        elif line.startswith("- ") or line.startswith("* "):
            style = styles["BodyText"]
            text = "• " + line[2:]
        else:
            style = styles["BodyText"]
            text = line
        text = escape(text).replace("**", "")
        story.append(Paragraph(text, style))
        story.append(Spacer(1, 4))
    doc.build(story)
    return buffer.getvalue()
