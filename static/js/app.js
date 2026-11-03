document.addEventListener("DOMContentLoaded", function () {

    const searchInput = document.getElementById("assetSearch");
    const table = document.getElementById("assetTable");

    if (!searchInput || !table) {
        return;
    }

    searchInput.addEventListener("input", function () {

        const query = searchInput.value.toLowerCase();

        const rows = table.querySelectorAll("tbody tr");

        rows.forEach(function (row) {

            const text = row.textContent.toLowerCase();

            if (text.includes(query)) {
                row.style.display = "";
            } else {
                row.style.display = "none";
            }

        });

    });

});