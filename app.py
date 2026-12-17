
from flask import Flask, send_file, request, jsonify
from io import BytesIO
from datetime import datetime

import requests

from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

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


# Tamil to English Translation
@app.route("/translate", methods=["POST"])
def translate_text():

    data = request.get_json() or {}
    tamil_text = data.get("text", "").strip()

    if not tamil_text:
        return jsonify({"error": "No text received"}), 400

    try:
        response = requests.get(
            "https://api.mymemory.translated.net/get",
            params={
                "q": tamil_text,
                "langpair": "ta|en"
            },
            timeout=15
        )

        response.raise_for_status()
        result = response.json()

        if result.get("responseStatus") != 200:
            return jsonify({
                "error": "Translation service unavailable"
            }), 503

        english_text = result.get(
            "responseData", {}
        ).get("translatedText", "")

        if not english_text:
            return jsonify({
                "error": "Translation not found"
            }), 503

        return jsonify({
            "translation": english_text
        })

    except Exception as e:
        print("Translation Error:", str(e))
        return jsonify({
            "error": "Translation service error"
        }), 503


# Generate Invoice PDF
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
        Paragraph(
            "Customer: " + str(customer),
            styles["Normal"]
        ),
        Paragraph(
            "Date: " + datetime.now().strftime("%d-%m-%Y"),
            styles["Normal"]
        ),
        Spacer(1, 20)
    ]

    table_data = [
        ["Product", "Quantity", "Price", "Amount"]
    ]

    total = 0

    for item in items:

        name = str(item["product"])
        qty = float(item["quantity"])
        price = float(item["price"])

        amount = qty * price
        total += amount

        table_data.append([
            name,
            str(qty),
            f"Rs. {price:.2f}",
            f"Rs. {amount:.2f}"
        ])

    table_data.append([
        "", "", "Total", f"Rs. {total:.2f}"
    ])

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
