document.addEventListener("DOMContentLoaded", () => {
    const qrContainers = document.querySelectorAll("[data-qr-value]");
    if (!qrContainers.length || typeof QRCode === "undefined") {
        return;
    }

    qrContainers.forEach((container) => {
        const value = container.dataset.qrValue;
        if (!value) {
            return;
        }

        const size = Math.min(container.dataset.qrSize || 128, 256);
        const qr = new QRCode(container, {
            text: value,
            width: size,
            height: size,
            colorDark: "#000000",
            colorLight: "#ffffff",
            correctLevel: QRCode.CorrectLevel.H,
        });

        const label = container.dataset.qrLabel;
        if (label) {
            const caption = document.createElement("small");
            caption.className = "text-muted wallet-pass-qr__caption";
            caption.innerText = label;
            container.appendChild(caption);
        }
    });
});


