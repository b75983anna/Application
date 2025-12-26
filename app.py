from flask import Flask, render_template, request, send_file
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import io
import csv
from flask import Response

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("alga.html")

@app.route("/pdf", methods=["POST"])
def pdf():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle

    import io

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
    doc = SimpleDocTemplate(buffer, pagesize=A4)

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
        fontSize=12,
        leading=16
    )

    # Build PDF content
    story = []
    story.append(Paragraph("Algu aprēķina PDF (2025)", title_style))
    story.append(Spacer(1, 20))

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

    for title, value in rows:
        # show hours with "H", others with "EUR"
        unit = "HH:MM" if title == "Nostrādātās stundas" else "EUR"
        story.append(Paragraph(f"<b>{title}:</b> {value} {unit}", lv_style))
        story.append(Spacer(1, 10))

    doc.build(story)
    buffer.seek(0)

    return send_file(
        buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name="algu_aprekins.pdf"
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
