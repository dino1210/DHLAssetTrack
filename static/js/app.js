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

const emailUsername = document.getElementById("emailUsername");
const emailAddress = document.getElementById("emailAddress");

if (emailUsername && emailAddress) {

    emailUsername.addEventListener("input", function () {

        const username = emailUsername.value.trim();

        emailAddress.value = username
            ? username + "@dhl.com"
            : "";

    });

}

const addLaptopForm = document.querySelector(
    '#addLaptopModal form'
);

if (addLaptopForm && emailUsername && emailAddress) {

    addLaptopForm.addEventListener("submit", function () {

        const username = emailUsername.value.trim();

        emailAddress.value = username
            ? username + "@dhl.com"
            : "";

    });

}

const addAccessoryButton =
    document.getElementById("addAccessoryButton");

const accessoryList =
    document.getElementById("accessoryList");

const accessoryEmptyState =
    document.getElementById("accessoryEmptyState");


if (addAccessoryButton && accessoryList) {

    addAccessoryButton.addEventListener(
        "click",
        function () {

            if (accessoryEmptyState) {
                accessoryEmptyState.style.display = "none";
            }


            const row = document.createElement("div");

            row.className =
                "accessory-row row g-2 align-items-end mb-3";


            row.innerHTML = `

                <div class="col-md-5">

                    <label class="form-label">
                        Accessory Type
                    </label>

                    <select
                        name="accessory_type"
                        class="form-select"
                    >

                        <option value="">
                            Select accessory
                        </option>

                        <option value="Laptop Charger">
                            Laptop Charger
                        </option>

                        <option value="Monitor">
                            Monitor
                        </option>

                        <option value="Keyboard">
                            Keyboard
                        </option>

                        <option value="Mouse">
                            Mouse
                        </option>

                        <option value="Docking Station">
                            Docking Station
                        </option>

                        <option value="Docking Station Charger">
                            Docking Station Charger
                        </option>

                        <option value="Type-C to RJ45">
                            Type-C to RJ45
                        </option>

                        <option value="Other">
                            Other
                        </option>

                    </select>

                </div>


                <div class="col-md-6">

                    <label class="form-label">
                        Serial / Asset Number
                    </label>

                    <input
                        type="text"
                        name="accessory_serial"
                        class="form-control"
                        placeholder="Enter serial number"
                    >

                </div>


                <div class="col-md-1">

                    <button
                        type="button"
                        class="btn btn-outline-danger remove-accessory w-100"
                        title="Remove accessory"
                    >
                        <i class="fa-solid fa-trash"></i>
                    </button>

                </div>

            `;


            accessoryList.appendChild(row);


            row
                .querySelector(".remove-accessory")
                .addEventListener(
                    "click",
                    function () {

                        row.remove();

                        const remainingRows =
                            accessoryList.querySelectorAll(
                                ".accessory-row"
                            );

                        if (
                            remainingRows.length === 0 &&
                            accessoryEmptyState
                        ) {
                            accessoryEmptyState.style.display =
                                "flex";
                        }

                    }
                );

        }
    );

}