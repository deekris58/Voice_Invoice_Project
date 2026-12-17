
from flask import Flask, send_file, request, jsonify
from io import BytesIO
from datetime import datetime

from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from deep_translator import GoogleTranslator
app = Flask(__name__)

@app.route("/")
def home():
    return send_file("index.html")

@app.route("/style.css")
def css():
    return send_file("style.css")

@app.route("/script.js")
def js():
    return send_file("script.js")
@app.route("/translate", methods=["POST"])
def translate_text():
    data = request.get_json()
    tamil_text = data.get("text", "")

    try:
        english_text = GoogleTranslator(
            source="ta",
            target="en"
        ).translate(tamil_text)

        return jsonify({"translation": english_text})

    except Exception as e:
        print("Translation Error:", str(e))
        return jsonify({"error": str(e)}), 500
@app.route("/download_invoice", methods=["POST"])
def download_invoice():
    data = request.get_json()

    if not data:
        return jsonify({"error": "No invoice data"}), 400

    customer = data.get("customer", "Customer")
    items = data.get("items", [])

    buffer = BytesIO()
    pdf = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()

    content = [
        Paragraph("VOICE TO INVOICE", styles["Title"]),
        Spacer(1, 20),
        Paragraph("Customer: " + str(customer), styles["Normal"]),
        Paragraph(
            "Date: " + datetime.now().strftime("%d-%m-%Y"),
            styles["Normal"]
        ),
        Spacer(1, 20)
    ]

    table_data = [["Product", "Quantity", "Price", "Amount"]]

    total = 0

    for item in items:
        name = str(item["product"])
        qty = float(item["quantity"])
        price = float(item["price"])
        amount = qty * price
        total += amount

        table_data.append([
            name, str(qty), f"Rs. {price:.2f}",
            f"Rs. {amount:.2f}"
        ])

    table_data.append(["", "", "Total", f"Rs. {total:.2f}"])

    table = Table(table_data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 1, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
        ("BACKGROUND", (0, -1), (-1, -1), colors.lightgrey)
    ]))

    content.append(table)
    pdf.build(content)

    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="invoice.pdf",
        mimetype="application/pdf"
    )

if __name__ == "__main__":
    app.run(debug=True)
