
let total = 0;
let invoiceItems = [];

function addItem() {
    let product = document.getElementById("product").value;
    let quantity = Number(document.getElementById("quantity").value);
    let price = Number(document.getElementById("price").value);

    if (product === "" || quantity <= 0 || price <= 0) {
        alert("Enter valid product details!");
        return;
    }

    let amount = quantity * price;

    invoiceItems.push({
        product: product,
        quantity: quantity,
        price: price
    });

    total += amount;

    let item = document.createElement("li");
    item.textContent =
        product + " - " + quantity +
        " x Rs." + price + " = Rs." + amount;

    document.getElementById("items").appendChild(item);
    document.getElementById("total").textContent = total;

    document.getElementById("product").value = "";
    document.getElementById("quantity").value = "";
    document.getElementById("price").value = "";
}

function startVoice() {
    const SpeechRecognition =
        window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert("Please use Google Chrome.");
        return;
    }

    let recognition = new SpeechRecognition();
    recognition.lang = "en-IN";

    recognition.onresult = function(event) {
        document.getElementById("product").value =
            event.results[0][0].transcript;
    };

    recognition.start();
}

async function generateInvoice() {
    let customer = document.getElementById("customer").value;

    if (customer === "" || invoiceItems.length === 0) {
        alert("Enter customer and product details!");
        return;
    }

    try {
        let response = await fetch("/download_invoice", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                customer: customer,
                items: invoiceItems
            })
        });

        if (!response.ok) {
            throw new Error("Invoice generation failed");
        }

        let blob = await response.blob();
        let url = URL.createObjectURL(blob);

        let link = document.createElement("a");
        link.href = url;
        link.download = "invoice.pdf";
        link.click();

        URL.revokeObjectURL(url);

        alert("Invoice PDF downloaded successfully!");

    } catch (error) {
        alert("Error generating invoice. Please try again.");
    }
}
