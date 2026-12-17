
let invoiceItems = [];

function addItem() {
    let product = document.getElementById("product").value;
    let quantity = Number(document.getElementById("quantity").value);
    let price = Number(document.getElementById("price").value);

    if (product.trim() === "" || quantity <= 0 || price <= 0) {
        alert("Enter valid product details!");
        return;
    }

    let amount = quantity * price;

    invoiceItems.push({
        product: product,
        quantity: quantity,
        price: price
    });

    let itemList = document.getElementById("itemList");

    let li = document.createElement("li");
    li.textContent = `${product} - Qty: ${quantity} - Price: ₹${price} - Amount: ₹${amount}`;

    itemList.appendChild(li);

    updateTotal();

    document.getElementById("product").value = "";
    document.getElementById("quantity").value = "";
    document.getElementById("price").value = "";
}

function updateTotal() {
    let total = 0;

    invoiceItems.forEach(item => {
        total += item.quantity * item.price;
    });

    document.getElementById("total").textContent =
        "Total: ₹" + total;
}

function startVoice() {
    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert("Voice input is not supported in this browser.");
        return;
    }

    const recognition = new SpeechRecognition();

    recognition.lang = "ta-IN";
    recognition.start();

    recognition.onresult = async function(event) {
        const tamilText = event.results[0][0].transcript;

        try {
            const response = await fetch("/translate", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    text: tamilText
                })
            });

            const data = await response.json();

            if (data.translation) {
                document.getElementById("product").value =
                    data.translation;

                // Quantity and price enter pannitu Add Product click pannu
                alert("English translation: " + data.translation);
            } else {
                alert("Translation failed. Try again.");
            }
        } catch (error) {
            alert("Server error. Please try again.");
        }
    };

    recognition.onerror = function(event) {
        alert("Voice error: " + event.error);
    };
}

async function generateInvoice() {
    let customer = document.getElementById("customer").value;

    if (customer.trim() === "" || invoiceItems.length === 0) {
        alert("Enter customer name and add products!");
        return;
    }

    try {
        const response = await fetch("/download_invoice", {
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
            alert("Invoice generation failed!");
            return;
        }

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);

        const link = document.createElement("a");
        link.href = url;
        link.download = "invoice.pdf";
        link.click();

        window.URL.revokeObjectURL(url);

    } catch (error) {
        alert("Unable to generate invoice!");
    }
}
