document.addEventListener("DOMContentLoaded", () => {
    const alerts = document.querySelectorAll(".alert");
    alerts.forEach((alert) => {
        setTimeout(() => {
            alert.classList.add("alert--hide");
        }, 4500);
    });

    const searchInputs = document.querySelectorAll("[data-table-filter]");
    searchInputs.forEach((input) => {
        input.addEventListener("input", (event) => {
            const query = event.target.value.trim().toLowerCase();
            const tableSelector = event.target.dataset.tableFilter;
            const table = document.querySelector(tableSelector);
            if (!table) {
                return;
            }
            table.querySelectorAll("tbody tr").forEach((row) => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(query) ? "" : "none";
            });
        });
    });
});


