// ========================================
// INVENTORY FILTERS
// ========================================

document.addEventListener("DOMContentLoaded", function () {

    const table =
        document.getElementById("assetTable");

    const searchInput =
        document.getElementById("assetSearch");

    const statusFilter =
        document.getElementById("statusFilter");

    const facilityFilter =
        document.getElementById("facilityFilter");

    const functionFilter =
        document.getElementById("functionFilter");

    const clearButton =
        document.getElementById("clearInventoryFilters");

    const countElement =
        document.getElementById("visibleAssetCount");

    const emptyRow =
        document.getElementById("filterEmptyRow");


    if (!table) {
        return;
    }


    const rows =
        table.querySelectorAll(
            "tbody tr.asset-row"
        );


    function applyInventoryFilters() {

        const search =
            searchInput
                ? searchInput.value
                    .trim()
                    .toLowerCase()
                : "";


        const status =
            statusFilter
                ? statusFilter.value.toUpperCase()
                : "";


        const facility =
            facilityFilter
                ? facilityFilter.value.toUpperCase()
                : "";


        const functionValue =
            functionFilter
                ? functionFilter.value.toUpperCase()
                : "";


        let visibleCount = 0;


        rows.forEach(function (row) {

            const rowText =
                row.textContent.toLowerCase();


            const rowStatus =
                (row.dataset.status || "")
                    .toUpperCase();


            const rowFacility =
                (row.dataset.facility || "")
                    .toUpperCase();


            const rowFunction =
                (row.dataset.function || "")
                    .toUpperCase();


            const matchesSearch =
                !search ||
                rowText.includes(search);


            const matchesStatus =
                !status ||
                rowStatus === status;


            const matchesFacility =
                !facility ||
                rowFacility === facility;


            const matchesFunction =
                !functionValue ||
                rowFunction === functionValue;


            const visible =
                matchesSearch &&
                matchesStatus &&
                matchesFacility &&
                matchesFunction;


            row.style.display =
                visible ? "" : "none";


            if (visible) {
                visibleCount++;
            }

        });


        if (countElement) {
            countElement.textContent =
                visibleCount;
        }


        if (emptyRow) {

            emptyRow.style.display =
                visibleCount === 0 &&
                rows.length > 0
                    ? ""
                    : "none";

        }

    }


    [
        searchInput,
        statusFilter,
        facilityFilter,
        functionFilter
    ].forEach(function (control) {

        if (!control) {
            return;
        }

        control.addEventListener(
            control.tagName === "INPUT"
                ? "input"
                : "change",
            applyInventoryFilters
        );

    });


    if (clearButton) {

        clearButton.addEventListener(
            "click",
            function () {

                if (searchInput) {
                    searchInput.value = "";
                }

                if (statusFilter) {
                    statusFilter.value = "";
                }

                if (facilityFilter) {
                    facilityFilter.value = "";
                }

                if (functionFilter) {
                    functionFilter.value = "";
                }

                applyInventoryFilters();

            }
        );

    }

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

// ========================================
// AUDIT LOG
// ========================================

document.addEventListener("DOMContentLoaded", function () {

    const searchInput =
        document.getElementById("auditSearch");

    const actionFilter =
        document.getElementById("auditActionFilter");

    const typeFilter =
        document.getElementById("auditTypeFilter");

    const clearButton =
        document.getElementById("clearAuditFilters");

    const table =
        document.getElementById("auditTable");


    if (!table) {
        return;
    }


    const rows =
        table.querySelectorAll("tbody tr[data-action]");


    function filterAuditLog() {

        const search =
            searchInput
                ? searchInput.value.toLowerCase()
                : "";

        const action =
            actionFilter
                ? actionFilter.value
                : "";

        const assetType =
            typeFilter
                ? typeFilter.value
                : "";


        rows.forEach(function (row) {

            const rowText =
                row.textContent.toLowerCase();

            const rowAction =
                row.dataset.action || "";

            const rowType =
                row.dataset.type || "";


            const matchesSearch =
                !search ||
                rowText.includes(search);


            const matchesAction =
                !action ||
                rowAction === action;


            const matchesType =
                !assetType ||
                rowType === assetType;


            row.style.display =
                matchesSearch &&
                matchesAction &&
                matchesType

                    ? ""

                    : "none";

        });

    }


    if (searchInput) {

        searchInput.addEventListener(
            "input",
            filterAuditLog
        );

    }


    if (actionFilter) {

        actionFilter.addEventListener(
            "change",
            filterAuditLog
        );

    }


    if (typeFilter) {

        typeFilter.addEventListener(
            "change",
            filterAuditLog
        );

    }


    if (clearButton) {

        clearButton.addEventListener(
            "click",
            function () {

                if (searchInput) {
                    searchInput.value = "";
                }

                if (actionFilter) {
                    actionFilter.value = "";
                }

                if (typeFilter) {
                    typeFilter.value = "";
                }

                filterAuditLog();

            }
        );

    }

});

/* ========================================
   ASSET DETAIL TAB FROM QUERY STRING
======================================== */

const assetTabs =
    document.getElementById("assetTabs");

if (assetTabs) {

    const params =
        new URLSearchParams(
            window.location.search
        );

    const requestedTab =
        params.get("tab");

    if (requestedTab) {

        const tabButton =
            document.querySelector(
                `[data-bs-target="#${requestedTab}"]`
            );

        if (tabButton) {

            const tab =
                new bootstrap.Tab(tabButton);

            tab.show();

        }

    }

}

/* ========================================
   ARCHIVED ASSET FILTERS
======================================== */

const archiveSearch =
    document.getElementById("archiveSearch");

const archiveTypeFilter =
    document.getElementById("archiveTypeFilter");

const archiveFacilityFilter =
    document.getElementById("archiveFacilityFilter");

const clearArchiveFilters =
    document.getElementById("clearArchiveFilters");

const archiveTable =
    document.getElementById("archiveTable");

const archiveNoResults =
    document.getElementById("archiveNoResults");


function filterArchivedAssets() {

    if (!archiveTable) {
        return;
    }


    const search = archiveSearch
        ? archiveSearch.value.trim().toLowerCase()
        : "";

    const type = archiveTypeFilter
        ? archiveTypeFilter.value.toUpperCase()
        : "";

    const facility = archiveFacilityFilter
        ? archiveFacilityFilter.value.toUpperCase()
        : "";


    const rows = archiveTable.querySelectorAll(
        "tbody tr.archive-row"
    );

    let visibleRows = 0;


    rows.forEach(function (row) {

        const rowText =
            row.textContent.toLowerCase();

        const rowType =
            (row.dataset.type || "").toUpperCase();

        const rowFacility =
            (row.dataset.facility || "").toUpperCase();


        const matchesSearch =
            !search ||
            rowText.includes(search);

        const matchesType =
            !type ||
            rowType === type;

        const matchesFacility =
            !facility ||
            rowFacility === facility;


        const shouldShow =
            matchesSearch &&
            matchesType &&
            matchesFacility;


        row.style.display =
            shouldShow ? "" : "none";


        if (shouldShow) {
            visibleRows++;
        }

    });


    if (archiveNoResults) {

        archiveNoResults.style.display =
            rows.length > 0 &&
            visibleRows === 0
                ? ""
                : "none";

    }

}


if (archiveSearch) {

    archiveSearch.addEventListener(
        "input",
        filterArchivedAssets
    );

}


if (archiveTypeFilter) {

    archiveTypeFilter.addEventListener(
        "change",
        filterArchivedAssets
    );

}


if (archiveFacilityFilter) {

    archiveFacilityFilter.addEventListener(
        "change",
        filterArchivedAssets
    );

}


if (clearArchiveFilters) {

    clearArchiveFilters.addEventListener(
        "click",
        function () {

            archiveSearch.value = "";
            archiveTypeFilter.value = "";
            archiveFacilityFilter.value = "";

            filterArchivedAssets();

        }
    );

}

// ========================================
// EDIT LAPTOP SAVE CONFIRMATION
// ========================================

document.addEventListener("DOMContentLoaded", function () {

    const editModalElement =
        document.getElementById("editLaptopModal");

    const editForm =
        document.getElementById("editLaptopForm");

    const reviewButton =
        document.getElementById("reviewLaptopChangesButton");

    const confirmModalElement =
        document.getElementById("saveLaptopConfirmModal");

    const confirmButton =
        document.getElementById("confirmLaptopSaveButton");

    const cancelButton =
        document.getElementById("cancelLaptopSaveButton");


    if (
        !editModalElement ||
        !editForm ||
        !reviewButton ||
        !confirmModalElement ||
        !confirmButton
    ) {
        return;
    }


    const editModal =
        bootstrap.Modal.getOrCreateInstance(
            editModalElement
        );


    const confirmModal =
        bootstrap.Modal.getOrCreateInstance(
            confirmModalElement
        );


    // ----------------------------------------
    // REVIEW SAVE
    // ----------------------------------------

    reviewButton.addEventListener(
        "click",
        function () {

            // Let browser enforce required fields first.

            if (!editForm.checkValidity()) {

                editForm.reportValidity();

                return;
            }


            const model =
                document.getElementById("editModel")
                    .value
                    .trim();

            const serial =
                document.getElementById("editSerial")
                    .value
                    .trim();

            const name =
                document.getElementById("editName")
                    .value
                    .trim();


            document.getElementById(
                "saveConfirmModel"
            ).textContent =
                model || "Laptop";


            document.getElementById(
                "saveConfirmSerial"
            ).textContent =
                serial || "-";


            document.getElementById(
                "saveConfirmName"
            ).textContent =
                name || "Unassigned";


            /*
             * Hide Edit first.
             * Only show confirmation after Bootstrap finishes
             * closing the first modal.
             */

            editModalElement.addEventListener(
                "hidden.bs.modal",
                function showConfirmation() {

                    confirmModal.show();

                },
                {
                    once: true
                }
            );


            editModal.hide();

        }
    );


    // ----------------------------------------
    // CONFIRM SAVE
    // ----------------------------------------

    confirmButton.addEventListener(
        "click",
        function () {

            /*
             * requestSubmit() triggers your existing
             * submit listener, including the DHL email
             * reconstruction before the POST.
             */

            editForm.requestSubmit();

        }
    );


    // ----------------------------------------
    // CANCEL CONFIRMATION
    // ----------------------------------------

    if (cancelButton) {

        cancelButton.addEventListener(
            "click",
            function () {

                confirmModalElement.addEventListener(
                    "hidden.bs.modal",
                    function reopenEditModal() {

                        editModal.show();

                    },
                    {
                        once: true
                    }
                );


                confirmModal.hide();

            }
        );

    }

});