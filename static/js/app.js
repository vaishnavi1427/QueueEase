
document.addEventListener("DOMContentLoaded", function () {

    // Patient search
    const searchInput = document.getElementById("patientSearch");
    const patientTable = document.getElementById("patientTable");

    if (searchInput && patientTable) {
        searchInput.addEventListener("input", function () {
            const searchText = searchInput.value.toLowerCase();
            const rows = patientTable.querySelectorAll("tbody tr");

            rows.forEach(function (row) {
                const rowText = row.innerText.toLowerCase();

                if (rowText.includes(searchText)) {
                    row.style.display = "";
                } else {
                    row.style.display = "none";
                }
            });
        });
    }

});
