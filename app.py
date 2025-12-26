from flask import Flask, render_template, request, send_file
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_RIGHT
import io
import csv
from flask import Response
import datetime

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("alga.html")

@app.route("/pdf", methods=["POST"])
def pdf():
    # Register a font that supports Latvian letters
    pdfmetrics.registerFont(TTFont('DejaVu', 'fonts/DejaVuSans.ttf'))

    # Read form values
    hourly = request.form.get("hourly", "0.00")
    hours = request.form.get("hours", "0.00")
    bruto = request.form.get("bruto", "0.00")
    dd = request.form.get("dd", "0.00")
    vsaoi_dn = request.form.get("vsaoi_dn", "0.00")
    vsaio = request.form.get("vsaio", "0.00")
    iin = request.form.get("iin", "0.00")
    rn = request.form.get("rn", "0.00")
    neto = request.form.get("neto", "0.00")
    employerCosts = request.form.get("employerCosts", "0.00")

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=40, rightMargin=40, topMargin=40, bottomMargin=40)

    # Styles with Latvian font
    title_style = ParagraphStyle(
        'TitleLV',
        fontName='DejaVu',
        fontSize=18,
        leading=22
    )

    lv_style = ParagraphStyle(
        'LV',
        fontName='DejaVu',
        fontSize=11,
        leading=14
    )

    value_style = ParagraphStyle(
        'ValueRight',
        fontName='DejaVu',
        fontSize=11,
        leading=14,
        alignment=TA_RIGHT
    )

    # Build table data (two columns: label, value)
    rows = [
        ("Stundas likme", hourly),
        ("Nostrādātās stundas", hours),
        ("Bruto alga", bruto),
        ("VSAOI darba devējs (23.59%)", dd),
        ("VSAOI darba ņēmējs (10.5%)", vsaoi_dn),
        ("VSAOI kopā", vsaio),
        ("IIN (25.5%)", iin),
        ("Riska nodeva", rn),
        ("Neto alga", neto),
        ("Darba devēja izmaksas kopā", employerCosts),
    ]

    # Prepare table cells with Paragraphs so font is applied
    table_data = []
    for title, value in rows:
        # use "H" for hours row, otherwise "EUR"
        unit = "HH:MM" if title == "Nostrādātās stundas" else "EUR"
        label_cell = Paragraph(f"<b>{title}</b>", lv_style)
        value_cell = Paragraph(f"{value} {unit}", value_style)
        table_data.append([label_cell, value_cell])

    # Table styling similar to Bootstrap (striped, bordered, special row colors)
    table = Table(table_data, colWidths=[330, 150], hAlign='LEFT')

    # base style: grid, padding
    style = TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#dee2e6")),  # light border
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ])

    # Apply zebra striping (like table-striped)
    for i in range(len(table_data)):
        if i % 2 == 1:
            style.add('BACKGROUND', (0,i), (-1,i), colors.HexColor("#f8f9fa"))

    # Highlight specific rows to mimic bootstrap contextual classes
    # Bruto alga -> primary
    for idx, (title, _) in enumerate(rows):
        if title == "Bruto alga":
            style.add('BACKGROUND', (0, idx), (-1, idx), colors.HexColor("#cfe2ff"))
        if title == "Neto alga":
            style.add('BACKGROUND', (0, idx), (-1, idx), colors.HexColor("#d1e7dd"))
        if title == "Darba devēja izmaksas kopā":
            style.add('BACKGROUND', (0, idx), (-1, idx), colors.HexColor("#fff3cd"))

    # Slightly bolder label column
    style.add('FONTNAME', (0,0), (0,-1), 'DejaVu')
    style.add('FONTNAME', (1,0), (1,-1), 'DejaVu')
    style.add('FONTSIZE', (0,0), (-1,-1), 11)

    table.setStyle(style)

    # Build PDF
    story = []
    # dynamic month name in Latvian
    now = datetime.datetime.now()
    months_lv = ["janvāris", "februāris", "marts", "aprīlis", "maijs", "jūnijs",
                 "jūlijs", "augusts", "septembris", "oktobris", "novembris", "decembris"]
    month_name = months_lv[now.month - 1].capitalize()
    story.append(Paragraph(f"Algu aprēķins — {month_name} {now.year}", title_style))
    story.append(Spacer(1, 12))
    story.append(table)

    doc.build(story)
    buffer.seek(0)

    # send_file with compatibility for older Flask versions
    try:
        return send_file(
            buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name="algu_aprekins.pdf"
        )
    except TypeError:
        return send_file(
            buffer,
            mimetype="application/pdf",
            as_attachment=True,
            attachment_filename="algu_aprekins.pdf"
        )

@app.route("/csv", methods=["POST"])
def csv_export():
    data = [
        ("Stundas likme", request.form.get("hourly", "0.00")),
        ("Nostrādātās stundas", request.form.get("hours", "0.00")),
        ("Bruto alga", request.form.get("bruto", "0.00")),
        ("VSAOI darba devējs (23.59%)", request.form.get("dd", "0.00")),
        ("VSAOI darba ņēmējs (10.5%)", request.form.get("vsaoi_dn", "0.00")),
        ("VSAOI kopā", request.form.get("vsaio", "0.00")),
        ("IIN (25.5%)", request.form.get("iin", "0.00")),
        ("Riska nodeva", request.form.get("rn", "0.00")),
        ("Neto alga", request.form.get("neto", "0.00")),
        ("Darba devēja izmaksas kopā", request.form.get("employerCosts", "0.00")),
    ]

    output = io.StringIO()
    writer = csv.writer(output, delimiter=";")

    writer.writerow(["Pozīcija", "Summa (EUR)"])
    for row in data:
        writer.writerow(row)

    output.seek(0)

    return Response(
        output,
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=algu_aprekins.csv"
        }
    )


if __name__ == "__main__":
    app.run(debug=True)
