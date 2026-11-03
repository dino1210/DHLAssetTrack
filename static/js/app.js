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

// ========================================
// EDIT LAPTOP MODAL
// ========================================

document.addEventListener("DOMContentLoaded", function () {

    const editLaptopModal =
        document.getElementById("editLaptopModal");

    const editLaptopForm =
        document.getElementById("editLaptopForm");

    if (!editLaptopModal || !editLaptopForm) {
        return;
    }


    editLaptopModal.addEventListener(
        "show.bs.modal",
        function (event) {

            const button = event.relatedTarget;

            if (!button) {
                return;
            }


            console.log("Editing asset:", button.dataset);


            // -----------------------------
            // FORM ACTION
            // -----------------------------

            const assetId = button.dataset.id || "";
            editLaptopForm.dataset.assetId = assetId;
            editLaptopForm.dataset.assetModel =
                button.dataset.model || "";

            editLaptopForm.dataset.assetSerial =
                button.dataset.serial || "";

            editLaptopForm.action =
                `/laptops/${assetId}/edit`;


            // -----------------------------
            // ASSIGNMENT
            // -----------------------------

            document.getElementById("editStatus").value =
                button.dataset.status || "";

            document.getElementById("editName").value =
                button.dataset.name || "";

            document.getElementById("editFacility").value =
                button.dataset.facility || "";

            document.getElementById("editFunction").value =
                button.dataset.function || "";


            // -----------------------------
            // EMAIL
            // -----------------------------

            const email = button.dataset.email || "";

            document.getElementById(
                "editEmailAddress"
            ).value = email;

            document.getElementById(
                "editEmailUsername"
            ).value =
                email.replace(/@dhl\.com$/i, "");


            // -----------------------------
            // DEVICE
            // -----------------------------

            document.getElementById("editModel").value =
                button.dataset.model || "";

            document.getElementById("editSerial").value =
                button.dataset.serial || "";

            document.getElementById("editComputer").value =
                button.dataset.computer || "";

            document.getElementById("editPO").value =
                button.dataset.po || "";

            document.getElementById("editAcquisition").value =
                button.dataset.acquisition || "";

            document.getElementById("editEOL").value =
                button.dataset.eol || "";


            // -----------------------------
            // ADDITIONAL INFO
            // -----------------------------

            document.getElementById(
                "editPreviousAssignee"
            ).value =
                button.dataset.previousAssignee || "";

            document.getElementById("editComments").value =
                button.dataset.comments || "";

            document.getElementById("editRemarks").value =
                button.dataset.remarks || "";

            document.getElementById("editAD").value =
                button.dataset.ad || "";


            // -----------------------------
            // SUBTITLE
            // -----------------------------

            const subtitle =
                document.getElementById(
                    "editLaptopSubtitle"
                );

            if (subtitle) {
                subtitle.textContent =
                    `${button.dataset.model || "Laptop"} • ${button.dataset.serial || ""}`;
            }

        }
    );


    // ========================================
    // BUILD DHL EMAIL BEFORE SAVE
    // ========================================

    editLaptopForm.addEventListener(
        "submit",
        function () {

            const username =
                document
                    .getElementById("editEmailUsername")
                    .value
                    .trim();

            document.getElementById(
                "editEmailAddress"
            ).value =
                username
                    ? `${username}@dhl.com`
                    : "";

        }
    );

});

// ========================================
// ARCHIVE LAPTOP
// ========================================

document.addEventListener("DOMContentLoaded", function () {

    const archiveButton =
        document.getElementById("archiveLaptopButton");

    const editForm =
        document.getElementById("editLaptopForm");

    const archiveForm =
        document.getElementById("archiveLaptopForm");

    const archiveModalElement =
        document.getElementById("archiveConfirmModal");

    if (
        !archiveButton ||
        !editForm ||
        !archiveForm ||
        !archiveModalElement
    ) {
        return;
    }


    archiveButton.addEventListener(
        "click",
        function () {

            const assetId =
                editForm.dataset.assetId;

            const model =
                editForm.dataset.assetModel || "Laptop";

            const serial =
                editForm.dataset.assetSerial || "-";


            if (!assetId) {
                return;
            }


            // Configure archive POST URL

            archiveForm.action =
                `/laptops/${assetId}/archive`;


            // Confirmation details

            document.getElementById(
                "archiveConfirmModel"
            ).textContent = model;

            document.getElementById(
                "archiveConfirmSerial"
            ).textContent = serial;


            // Close Edit modal first

            const editModalElement =
                document.getElementById(
                    "editLaptopModal"
                );

            const editModal =
                bootstrap.Modal.getInstance(
                    editModalElement
                );

            if (editModal) {
                editModal.hide();
            }


            // Then open confirmation modal

            const archiveModal =
                new bootstrap.Modal(
                    archiveModalElement
                );

            archiveModal.show();

        }
    );

});