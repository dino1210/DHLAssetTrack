// ========================================
// DHL ASSETTRACK
// ========================================

document.addEventListener(
    "DOMContentLoaded",
    function () {


        // ========================================
        // HELPERS
        // ========================================

        function getElement(id) {

            return document.getElementById(id);

        }


        function setValue(
            id,
            value
        ) {

            const element =
                getElement(id);


            if (!element) {
                return;
            }


            element.value =
                value || "";

        }


        function setText(
            id,
            value,
            fallback = "-"
        ) {

            const element =
                getElement(id);


            if (!element) {
                return;
            }


            element.textContent =
                value ||
                fallback;

        }


        function getData(
            button,
            name
        ) {

            if (!button) {
                return "";
            }


            return (
                button.dataset[name] ||
                ""
            );

        }


        function getModal(
            element
        ) {

            if (
                !element ||
                !window.bootstrap
            ) {
                return null;
            }


            return bootstrap.Modal
                .getOrCreateInstance(
                    element
                );

        }


        // ========================================
        // INVENTORY FILTERS
        // ========================================

        const assetTable =
            getElement("assetTable");

        const assetSearch =
            getElement("assetSearch");

        const statusFilter =
            getElement("statusFilter");

        const facilityFilter =
            getElement("facilityFilter");

        const functionFilter =
            getElement("functionFilter");

        const clearInventoryFilters =
            getElement(
                "clearInventoryFilters"
            );

        const visibleAssetCount =
            getElement(
                "visibleAssetCount"
            );

        const filterEmptyRow =
            getElement(
                "filterEmptyRow"
            );


        function applyInventoryFilters() {

            if (!assetTable) {
                return;
            }


            const rows =
                assetTable.querySelectorAll(
                    "tbody tr.asset-row"
                );


            const search =
                assetSearch
                    ? assetSearch.value
                        .trim()
                        .toLowerCase()
                    : "";


            const status =
                statusFilter
                    ? statusFilter.value
                        .toUpperCase()
                    : "";


            const facility =
                facilityFilter
                    ? facilityFilter.value
                        .toUpperCase()
                    : "";


            const functionValue =
                functionFilter
                    ? functionFilter.value
                        .toUpperCase()
                    : "";


            let visibleCount = 0;


            rows.forEach(
                function (row) {

                    const rowText =
                        row.textContent
                            .toLowerCase();


                    const rowStatus =
                        (
                            row.dataset.status ||
                            ""
                        ).toUpperCase();


                    const rowFacility =
                        (
                            row.dataset.facility ||
                            ""
                        ).toUpperCase();


                    const rowFunction =
                        (
                            row.dataset.function ||
                            ""
                        ).toUpperCase();


                    const visible =
                        (
                            !search ||
                            rowText.includes(
                                search
                            )
                        ) &&
                        (
                            !status ||
                            rowStatus ===
                            status
                        ) &&
                        (
                            !facility ||
                            rowFacility ===
                            facility
                        ) &&
                        (
                            !functionValue ||
                            rowFunction ===
                            functionValue
                        );


                    row.style.display =
                        visible
                            ? ""
                            : "none";


                    if (visible) {
                        visibleCount++;
                    }

                }
            );


            if (visibleAssetCount) {

                visibleAssetCount.textContent =
                    visibleCount;

            }


            if (filterEmptyRow) {

                filterEmptyRow.style.display =
                    (
                        visibleCount === 0 &&
                        rows.length > 0
                    )
                        ? ""
                        : "none";

            }

        }


        if (assetSearch) {

            assetSearch.addEventListener(
                "input",
                applyInventoryFilters
            );

        }


        [
            statusFilter,
            facilityFilter,
            functionFilter
        ].forEach(
            function (filter) {

                if (!filter) {
                    return;
                }


                filter.addEventListener(
                    "change",
                    applyInventoryFilters
                );

            }
        );


        if (clearInventoryFilters) {

            clearInventoryFilters
                .addEventListener(
                    "click",
                    function () {

                        if (assetSearch) {
                            assetSearch.value = "";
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


        // ========================================
        // ADD LAPTOP EMAIL
        // ========================================

        const laptopEmailUsername =
            getElement(
                "emailUsername"
            );

        const laptopEmailAddress =
            getElement(
                "emailAddress"
            );

        const addLaptopForm =
            document.querySelector(
                "#addLaptopModal form"
            );


        function buildLaptopEmail() {

            if (
                !laptopEmailUsername ||
                !laptopEmailAddress
            ) {
                return;
            }


            const username =
                laptopEmailUsername.value
                    .trim();


            laptopEmailAddress.value =
                username
                    ? `${username}@dhl.com`
                    : "";

        }


        if (laptopEmailUsername) {

            laptopEmailUsername
                .addEventListener(
                    "input",
                    buildLaptopEmail
                );

        }


        if (addLaptopForm) {

            addLaptopForm
                .addEventListener(
                    "submit",
                    buildLaptopEmail
                );

        }


        // ========================================
        // ADD LAPTOP ACCESSORIES
        // ========================================

        const addAccessoryButton =
            getElement(
                "addAccessoryButton"
            );

        const accessoryList =
            getElement(
                "accessoryList"
            );

        const accessoryEmptyState =
            getElement(
                "accessoryEmptyState"
            );


        function updateLaptopAccessoryEmpty() {

            if (
                !accessoryList ||
                !accessoryEmptyState
            ) {
                return;
            }


            const rows =
                accessoryList
                    .querySelectorAll(
                        ".accessory-row"
                    );


            accessoryEmptyState.style.display =
                rows.length === 0
                    ? "flex"
                    : "none";

        }


        if (
            addAccessoryButton &&
            accessoryList
        ) {

            addAccessoryButton
                .addEventListener(
                    "click",
                    function () {

                        const row =
                            document.createElement(
                                "div"
                            );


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
                                >
                                    <i class="fa-solid fa-trash"></i>
                                </button>

                            </div>

                        `;


                        accessoryList.appendChild(
                            row
                        );


                        updateLaptopAccessoryEmpty();


                        const removeButton =
                            row.querySelector(
                                ".remove-accessory"
                            );


                        if (removeButton) {

                            removeButton
                                .addEventListener(
                                    "click",
                                    function () {

                                        row.remove();

                                        updateLaptopAccessoryEmpty();

                                    }
                                );

                        }

                    }
                );

        }

        // ========================================
        // THEME TOGGLE
        // ========================================

        const themeToggle =
            getElement("themeToggle");

        const themeToggleIcon =
            getElement("themeToggleIcon");


        function applyThemeButtonState() {

            const darkModeEnabled =
                document.documentElement
                    .classList
                    .contains("dark-mode");


            if (themeToggleIcon) {

                themeToggleIcon.className =
                    darkModeEnabled
                        ? "fa-solid fa-sun"
                        : "fa-solid fa-moon";

            }


            if (themeToggle) {

                const label =
                    darkModeEnabled
                        ? "Switch to light mode"
                        : "Switch to dark mode";


                themeToggle.title = label;

                themeToggle.setAttribute(
                    "aria-label",
                    label
                );

            }

        }


        applyThemeButtonState();


        if (themeToggle) {

            themeToggle.addEventListener(
                "click",
                function () {

                    const darkModeEnabled =
                        document.documentElement
                            .classList
                            .toggle("dark-mode");


                    localStorage.setItem(
                        "assettrack-theme",
                        darkModeEnabled
                            ? "dark"
                            : "light"
                    );


                    applyThemeButtonState();

                }
            );

        }


        // ========================================
        // ADD DESKTOP USERS
        // ========================================

        const addDesktopUserButton =
            getElement(
                "addDesktopUserButton"
            );

        const desktopUserList =
            getElement(
                "desktopUserList"
            );

        const desktopUserEmptyState =
            getElement(
                "desktopUserEmptyState"
            );


        function updateDesktopUserEmpty() {

            if (
                !desktopUserList ||
                !desktopUserEmptyState
            ) {
                return;
            }


            const rows =
                desktopUserList
                    .querySelectorAll(
                        ".desktop-user-row"
                    );


            desktopUserEmptyState.style.display =
                rows.length === 0
                    ? "flex"
                    : "none";

        }


        if (
            addDesktopUserButton &&
            desktopUserList
        ) {

            addDesktopUserButton
                .addEventListener(
                    "click",
                    function () {

                        const row =
                            document.createElement(
                                "div"
                            );


                        row.className =
                            "desktop-user-row row g-2 align-items-end mb-3";


                        row.innerHTML = `

                            <div class="col-md-5">

                                <label class="form-label">
                                    User Name
                                </label>

                                <input
                                    type="text"
                                    name="desktop_user_name"
                                    class="form-control"
                                    placeholder="Enter user name"
                                    required
                                >

                            </div>


                            <div class="col-md-6">

                                <label class="form-label">
                                    Email Address
                                </label>

                                <input
                                    type="email"
                                    name="desktop_user_email"
                                    class="form-control"
                                    placeholder="firstname.lastname@dhl.com"
                                >

                            </div>


                            <div class="col-md-1">

                                <button
                                    type="button"
                                    class="btn btn-outline-danger remove-desktop-user w-100"
                                    title="Remove user"
                                >

                                    <i class="fa-solid fa-trash"></i>

                                </button>

                            </div>

                        `;


                        desktopUserList.appendChild(
                            row
                        );


                        updateDesktopUserEmpty();


                        const removeButton =
                            row.querySelector(
                                ".remove-desktop-user"
                            );


                        if (removeButton) {

                            removeButton
                                .addEventListener(
                                    "click",
                                    function () {

                                        row.remove();

                                        updateDesktopUserEmpty();

                                    }
                                );

                        }

                    }
                );

        }


        // ========================================
        // ADD DESKTOP ACCESSORIES
        // ========================================

        const addDesktopAccessoryButton =
            getElement(
                "addDesktopAccessoryButton"
            );

        const desktopAccessoryList =
            getElement(
                "desktopAccessoryList"
            );

        const desktopAccessoryEmptyState =
            getElement(
                "desktopAccessoryEmptyState"
            );


        function updateDesktopAccessoryEmpty() {

            if (
                !desktopAccessoryList ||
                !desktopAccessoryEmptyState
            ) {
                return;
            }


            const rows =
                desktopAccessoryList
                    .querySelectorAll(
                        ".desktop-accessory-row"
                    );


            desktopAccessoryEmptyState.style.display =
                rows.length === 0
                    ? "flex"
                    : "none";

        }


        if (
            addDesktopAccessoryButton &&
            desktopAccessoryList
        ) {

            addDesktopAccessoryButton
                .addEventListener(
                    "click",
                    function () {

                        const row =
                            document.createElement(
                                "div"
                            );


                        row.className =
                            "desktop-accessory-row row g-2 align-items-end mb-3";


                        row.innerHTML = `

                            <div class="col-md-5">

                                <label class="form-label">
                                    Accessory Type
                                </label>

                                <select
                                    name="desktop_accessory_type"
                                    class="form-select"
                                    required
                                >

                                    <option value="">
                                        Select accessory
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

                                    <option value="Headset">
                                        Headset
                                    </option>

                                    <option value="Webcam">
                                        Webcam
                                    </option>

                                    <option value="UPS">
                                        UPS
                                    </option>

                                    <option value="AVR">
                                        AVR
                                    </option>

                                    <option value="Speaker">
                                        Speaker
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
                                    name="desktop_accessory_serial"
                                    class="form-control"
                                    placeholder="Enter serial number"
                                >

                            </div>


                            <div class="col-md-1">

                                <button
                                    type="button"
                                    class="btn btn-outline-danger remove-desktop-accessory w-100"
                                    title="Remove accessory"
                                >

                                    <i class="fa-solid fa-trash"></i>

                                </button>

                            </div>

                        `;


                        desktopAccessoryList
                            .appendChild(row);


                        updateDesktopAccessoryEmpty();


                        const removeButton =
                            row.querySelector(
                                ".remove-desktop-accessory"
                            );


                        if (removeButton) {

                            removeButton
                                .addEventListener(
                                    "click",
                                    function () {

                                        row.remove();

                                        updateDesktopAccessoryEmpty();

                                    }
                                );

                        }

                    }
                );

        }


        // ========================================
        // RESET ADD DESKTOP MODAL
        // ========================================

        const addDesktopModal =
            getElement(
                "addDesktopModal"
            );


        if (addDesktopModal) {

            addDesktopModal
                .addEventListener(
                    "hidden.bs.modal",
                    function () {

                        const form =
                            getElement(
                                "addDesktopForm"
                            );


                        if (form) {
                            form.reset();
                        }


                        if (desktopUserList) {

                            desktopUserList
                                .querySelectorAll(
                                    ".desktop-user-row"
                                )
                                .forEach(
                                    function (row) {
                                        row.remove();
                                    }
                                );

                        }


                        if (desktopAccessoryList) {

                            desktopAccessoryList
                                .querySelectorAll(
                                    ".desktop-accessory-row"
                                )
                                .forEach(
                                    function (row) {
                                        row.remove();
                                    }
                                );

                        }


                        updateDesktopUserEmpty();

                        updateDesktopAccessoryEmpty();

                    }
                );

        }


        // ========================================
        // EDIT LAPTOP
        // ========================================

        const editLaptopModal =
            getElement(
                "editLaptopModal"
            );

        const editLaptopForm =
            getElement(
                "editLaptopForm"
            );


        if (
            editLaptopModal &&
            editLaptopForm
        ) {

            editLaptopModal
                .addEventListener(
                    "show.bs.modal",
                    function (event) {

                        const button =
                            event.relatedTarget;


                        if (!button) {
                            return;
                        }


                        const assetId =
                            getData(
                                button,
                                "id"
                            );


                        editLaptopForm.action =
                            `/laptops/${assetId}/edit`;


                        editLaptopForm.dataset.assetId =
                            assetId;

                        editLaptopForm.dataset.assetModel =
                            getData(
                                button,
                                "model"
                            );

                        editLaptopForm.dataset.assetSerial =
                            getData(
                                button,
                                "serial"
                            );


                        setValue(
                            "editStatus",
                            getData(
                                button,
                                "status"
                            )
                        );

                        setValue(
                            "editName",
                            getData(
                                button,
                                "name"
                            )
                        );

                        setValue(
                            "editFacility",
                            getData(
                                button,
                                "facility"
                            )
                        );

                        setValue(
                            "editFunction",
                            getData(
                                button,
                                "function"
                            )
                        );

                        setValue(
                            "editModel",
                            getData(
                                button,
                                "model"
                            )
                        );

                        setValue(
                            "editSerial",
                            getData(
                                button,
                                "serial"
                            )
                        );

                        setValue(
                            "editComputer",
                            getData(
                                button,
                                "computer"
                            )
                        );

                        setValue(
                            "editPO",
                            getData(
                                button,
                                "po"
                            )
                        );

                        setValue(
                            "editAcquisition",
                            getData(
                                button,
                                "acquisition"
                            )
                        );

                        setValue(
                            "editEOL",
                            getData(
                                button,
                                "eol"
                            )
                        );

                        setValue(
                            "editPreviousAssignee",
                            getData(
                                button,
                                "previousAssignee"
                            )
                        );

                        setValue(
                            "editComments",
                            getData(
                                button,
                                "comments"
                            )
                        );

                        setValue(
                            "editRemarks",
                            getData(
                                button,
                                "remarks"
                            )
                        );

                        setValue(
                            "editAD",
                            getData(
                                button,
                                "ad"
                            )
                        );


                        const email =
                            getData(
                                button,
                                "email"
                            );


                        setValue(
                            "editEmailAddress",
                            email
                        );


                        setValue(
                            "editEmailUsername",
                            email.replace(
                                /@dhl\.com$/i,
                                ""
                            )
                        );


                        setText(
                            "editLaptopSubtitle",
                            `${getData(button, "model") || "Laptop"} • ${getData(button, "serial") || "-"}`
                        );

                    }
                );


            editLaptopForm
                .addEventListener(
                    "submit",
                    function () {

                        const username =
                            getElement(
                                "editEmailUsername"
                            );


                        const address =
                            getElement(
                                "editEmailAddress"
                            );


                        if (
                            username &&
                            address
                        ) {

                            const value =
                                username.value
                                    .trim();


                            address.value =
                                value
                                    ? `${value}@dhl.com`
                                    : "";

                        }

                    }
                );

        }


        // ========================================
        // LAPTOP SAVE CONFIRMATION
        // ========================================

        const reviewLaptopButton =
            getElement(
                "reviewLaptopChangesButton"
            );

        const saveLaptopModalElement =
            getElement(
                "saveLaptopConfirmModal"
            );

        const confirmLaptopSaveButton =
            getElement(
                "confirmLaptopSaveButton"
            );

        const cancelLaptopSaveButton =
            getElement(
                "cancelLaptopSaveButton"
            );


        if (
            reviewLaptopButton &&
            editLaptopModal &&
            editLaptopForm &&
            saveLaptopModalElement
        ) {

            const editModal =
                getModal(
                    editLaptopModal
                );

            const saveModal =
                getModal(
                    saveLaptopModalElement
                );


            reviewLaptopButton
                .addEventListener(
                    "click",
                    function () {

                        if (
                            !editLaptopForm
                                .checkValidity()
                        ) {

                            editLaptopForm
                                .reportValidity();

                            return;

                        }


                        setText(
                            "saveConfirmModel",
                            getElement(
                                "editModel"
                            )?.value.trim(),
                            "Laptop"
                        );


                        setText(
                            "saveConfirmSerial",
                            getElement(
                                "editSerial"
                            )?.value.trim()
                        );


                        setText(
                            "saveConfirmName",
                            getElement(
                                "editName"
                            )?.value.trim(),
                            "Unassigned"
                        );


                        editLaptopModal
                            .addEventListener(
                                "hidden.bs.modal",
                                function () {

                                    saveModal.show();

                                },
                                {
                                    once: true
                                }
                            );


                        editModal.hide();

                    }
                );


            if (
                confirmLaptopSaveButton
            ) {

                confirmLaptopSaveButton
                    .addEventListener(
                        "click",
                        function () {

                            editLaptopForm
                                .requestSubmit();

                        }
                    );

            }


            if (
                cancelLaptopSaveButton
            ) {

                cancelLaptopSaveButton
                    .addEventListener(
                        "click",
                        function () {

                            saveLaptopModalElement
                                .addEventListener(
                                    "hidden.bs.modal",
                                    function () {

                                        editModal.show();

                                    },
                                    {
                                        once: true
                                    }
                                );


                            saveModal.hide();

                        }
                    );

            }

        }


        // ========================================
        // LAPTOP ARCHIVE
        // ========================================

        const archiveLaptopButton =
            getElement(
                "archiveLaptopButton"
            );

        const archiveLaptopForm =
            getElement(
                "archiveLaptopForm"
            );

        const archiveLaptopModalElement =
            getElement(
                "archiveConfirmModal"
            );


        if (
            archiveLaptopButton &&
            archiveLaptopForm &&
            editLaptopForm &&
            editLaptopModal &&
            archiveLaptopModalElement
        ) {

            const editModal =
                getModal(
                    editLaptopModal
                );

            const archiveModal =
                getModal(
                    archiveLaptopModalElement
                );


            archiveLaptopButton
                .addEventListener(
                    "click",
                    function () {

                        const assetId =
                            editLaptopForm.dataset
                                .assetId;


                        if (!assetId) {
                            return;
                        }


                        archiveLaptopForm.action =
                            `/laptops/${assetId}/archive`;


                        setText(
                            "archiveConfirmModel",
                            getElement(
                                "editModel"
                            )?.value.trim(),
                            "Laptop"
                        );


                        setText(
                            "archiveConfirmSerial",
                            getElement(
                                "editSerial"
                            )?.value.trim()
                        );


                        editLaptopModal
                            .addEventListener(
                                "hidden.bs.modal",
                                function () {

                                    archiveModal.show();

                                },
                                {
                                    once: true
                                }
                            );


                        editModal.hide();

                    }
                );

        }


        // ========================================
        // EDIT DESKTOP
        // ========================================

        const editDesktopModal =
            getElement(
                "editDesktopModal"
            );

        const editDesktopForm =
            getElement(
                "editDesktopForm"
            );


        if (
            editDesktopModal &&
            editDesktopForm
        ) {

            editDesktopModal
                .addEventListener(
                    "show.bs.modal",
                    function (event) {

                        const button =
                            event.relatedTarget;


                        if (!button) {
                            return;
                        }


                        const assetId =
                            getData(
                                button,
                                "id"
                            );


                        editDesktopForm.action =
                            `/desktops/${assetId}/edit`;


                        editDesktopForm.dataset.assetId =
                            assetId;

                        editDesktopForm.dataset.assetModel =
                            getData(
                                button,
                                "model"
                            );

                        editDesktopForm.dataset.assetSerial =
                            getData(
                                button,
                                "serial"
                            );


                        setValue(
                            "editDesktopStatus",
                            getData(
                                button,
                                "status"
                            )
                        );

                        setValue(
                            "editDesktopName",
                            getData(
                                button,
                                "name"
                            )
                        );

                        setValue(
                            "editDesktopFacility",
                            getData(
                                button,
                                "facility"
                            )
                        );

                        setValue(
                            "editDesktopFunction",
                            getData(
                                button,
                                "function"
                            )
                        );

                        setValue(
                            "editDesktopModel",
                            getData(
                                button,
                                "model"
                            )
                        );

                        setValue(
                            "editDesktopSerial",
                            getData(
                                button,
                                "serial"
                            )
                        );

                        setValue(
                            "editDesktopComputer",
                            getData(
                                button,
                                "computer"
                            )
                        );

                        setValue(
                            "editDesktopPO",
                            getData(
                                button,
                                "po"
                            )
                        );

                        setValue(
                            "editDesktopAcquisition",
                            getData(
                                button,
                                "acquisition"
                            )
                        );

                        setValue(
                            "editDesktopEOL",
                            getData(
                                button,
                                "eol"
                            )
                        );

                        setValue(
                            "editDesktopAD",
                            getData(
                                button,
                                "ad"
                            )
                        );

                        setValue(
                            "editDesktopComments",
                            getData(
                                button,
                                "comments"
                            )
                        );

                        setValue(
                            "editDesktopRemarks",
                            getData(
                                button,
                                "remarks"
                            )
                        );


                        const email =
                            getData(
                                button,
                                "email"
                            );


                        setValue(
                            "editDesktopEmailAddress",
                            email
                        );


                        setValue(
                            "editDesktopEmailUsername",
                            email.replace(
                                /@dhl\.com$/i,
                                ""
                            )
                        );


                        setText(
                            "editDesktopSubtitle",
                            `${getData(button, "model") || "Desktop"} • ${getData(button, "serial") || "-"}`
                        );

                    }
                );

        }


        // ========================================
        // DESKTOP SAVE CONFIRMATION
        // ========================================

        const reviewDesktopButton =
            getElement(
                "reviewDesktopChangesButton"
            );

        const saveDesktopModalElement =
            getElement(
                "saveDesktopConfirmModal"
            );

        const confirmDesktopSaveButton =
            getElement(
                "confirmDesktopSaveButton"
            );

        const cancelDesktopSaveButton =
            getElement(
                "cancelDesktopSaveButton"
            );


        if (
            reviewDesktopButton &&
            editDesktopModal &&
            editDesktopForm &&
            saveDesktopModalElement
        ) {

            const editModal =
                getModal(
                    editDesktopModal
                );

            const saveModal =
                getModal(
                    saveDesktopModalElement
                );


            reviewDesktopButton
                .addEventListener(
                    "click",
                    function () {

                        if (
                            !editDesktopForm
                                .checkValidity()
                        ) {

                            editDesktopForm
                                .reportValidity();

                            return;

                        }


                        setText(
                            "saveDesktopConfirmModel",
                            getElement(
                                "editDesktopModel"
                            )?.value.trim(),
                            "Desktop"
                        );


                        setText(
                            "saveDesktopConfirmSerial",
                            getElement(
                                "editDesktopSerial"
                            )?.value.trim()
                        );


                        setText(
                            "saveDesktopConfirmName",
                            getElement(
                                "editDesktopName"
                            )?.value.trim(),
                            "Shared Desktop"
                        );


                        editDesktopModal
                            .addEventListener(
                                "hidden.bs.modal",
                                function () {

                                    saveModal.show();

                                },
                                {
                                    once: true
                                }
                            );


                        editModal.hide();

                    }
                );


            if (
                confirmDesktopSaveButton
            ) {

                confirmDesktopSaveButton
                    .addEventListener(
                        "click",
                        function () {

                            editDesktopForm
                                .requestSubmit();

                        }
                    );

            }


            if (
                cancelDesktopSaveButton
            ) {

                cancelDesktopSaveButton
                    .addEventListener(
                        "click",
                        function () {

                            saveDesktopModalElement
                                .addEventListener(
                                    "hidden.bs.modal",
                                    function () {

                                        editModal.show();

                                    },
                                    {
                                        once: true
                                    }
                                );


                            saveModal.hide();

                        }
                    );

            }

        }


        // ========================================
        // DESKTOP ARCHIVE
        // ========================================

        const archiveDesktopButton =
            getElement(
                "archiveDesktopButton"
            );

        const archiveDesktopForm =
            getElement(
                "archiveDesktopForm"
            );

        const archiveDesktopModalElement =
            getElement(
                "archiveDesktopConfirmModal"
            );


        if (
            archiveDesktopButton &&
            archiveDesktopForm &&
            editDesktopForm &&
            editDesktopModal &&
            archiveDesktopModalElement
        ) {

            const editModal =
                getModal(
                    editDesktopModal
                );

            const archiveModal =
                getModal(
                    archiveDesktopModalElement
                );


            archiveDesktopButton
                .addEventListener(
                    "click",
                    function () {

                        const assetId =
                            editDesktopForm.dataset
                                .assetId;


                        if (!assetId) {
                            return;
                        }


                        archiveDesktopForm.action =
                            `/desktops/${assetId}/archive`;


                        setText(
                            "archiveDesktopConfirmModel",
                            getElement(
                                "editDesktopModel"
                            )?.value.trim(),
                            "Desktop"
                        );


                        setText(
                            "archiveDesktopConfirmSerial",
                            getElement(
                                "editDesktopSerial"
                            )?.value.trim()
                        );


                        editDesktopModal
                            .addEventListener(
                                "hidden.bs.modal",
                                function () {

                                    archiveModal.show();

                                },
                                {
                                    once: true
                                }
                            );


                        editModal.hide();

                    }
                );

        }


        // ========================================
        // AUDIT LOG FILTERS
        // ========================================

        const auditSearch =
            getElement(
                "auditSearch"
            );

        const auditActionFilter =
            getElement(
                "auditActionFilter"
            );

        const auditTypeFilter =
            getElement(
                "auditTypeFilter"
            );

        const clearAuditFilters =
            getElement(
                "clearAuditFilters"
            );

        const auditTable =
            getElement(
                "auditTable"
            );


        function filterAuditLog() {

            if (!auditTable) {
                return;
            }


            const rows =
                auditTable.querySelectorAll(
                    "tbody tr[data-action]"
                );


            const search =
                auditSearch
                    ? auditSearch.value
                        .trim()
                        .toLowerCase()
                    : "";


            const action =
                auditActionFilter
                    ? auditActionFilter.value
                    : "";


            const type =
                auditTypeFilter
                    ? auditTypeFilter.value
                    : "";


            rows.forEach(
                function (row) {

                    const rowText =
                        row.textContent
                            .toLowerCase();


                    const visible =
                        (
                            !search ||
                            rowText.includes(
                                search
                            )
                        ) &&
                        (
                            !action ||
                            row.dataset.action ===
                            action
                        ) &&
                        (
                            !type ||
                            row.dataset.type ===
                            type
                        );


                    row.style.display =
                        visible
                            ? ""
                            : "none";

                }
            );

        }


        if (auditSearch) {

            auditSearch
                .addEventListener(
                    "input",
                    filterAuditLog
                );

        }


        if (auditActionFilter) {

            auditActionFilter
                .addEventListener(
                    "change",
                    filterAuditLog
                );

        }


        if (auditTypeFilter) {

            auditTypeFilter
                .addEventListener(
                    "change",
                    filterAuditLog
                );

        }


        if (clearAuditFilters) {

            clearAuditFilters
                .addEventListener(
                    "click",
                    function () {

                        if (auditSearch) {
                            auditSearch.value = "";
                        }

                        if (auditActionFilter) {
                            auditActionFilter.value = "";
                        }

                        if (auditTypeFilter) {
                            auditTypeFilter.value = "";
                        }


                        filterAuditLog();

                    }
                );

        }


        // ========================================
        // ARCHIVED ASSET FILTERS
        // ========================================

        const archiveSearch =
            getElement(
                "archiveSearch"
            );

        const archiveTypeFilter =
            getElement(
                "archiveTypeFilter"
            );

        const archiveFacilityFilter =
            getElement(
                "archiveFacilityFilter"
            );

        const clearArchiveFilters =
            getElement(
                "clearArchiveFilters"
            );

        const archiveTable =
            getElement(
                "archiveTable"
            );

        const archiveNoResults =
            getElement(
                "archiveNoResults"
            );


        function filterArchivedAssets() {

            if (!archiveTable) {
                return;
            }


            const rows =
                archiveTable
                    .querySelectorAll(
                        "tbody tr.archive-row"
                    );


            const search =
                archiveSearch
                    ? archiveSearch.value
                        .trim()
                        .toLowerCase()
                    : "";


            const type =
                archiveTypeFilter
                    ? archiveTypeFilter.value
                        .toUpperCase()
                    : "";


            const facility =
                archiveFacilityFilter
                    ? archiveFacilityFilter.value
                        .toUpperCase()
                    : "";


            let visibleRows = 0;


            rows.forEach(
                function (row) {

                    const rowText =
                        row.textContent
                            .toLowerCase();


                    const rowType =
                        (
                            row.dataset.type ||
                            ""
                        ).toUpperCase();


                    const rowFacility =
                        (
                            row.dataset.facility ||
                            ""
                        ).toUpperCase();


                    const visible =
                        (
                            !search ||
                            rowText.includes(
                                search
                            )
                        ) &&
                        (
                            !type ||
                            rowType === type
                        ) &&
                        (
                            !facility ||
                            rowFacility ===
                            facility
                        );


                    row.style.display =
                        visible
                            ? ""
                            : "none";


                    if (visible) {
                        visibleRows++;
                    }

                }
            );


            if (archiveNoResults) {

                archiveNoResults.style.display =
                    (
                        rows.length > 0 &&
                        visibleRows === 0
                    )
                        ? ""
                        : "none";

            }

        }


        if (archiveSearch) {

            archiveSearch
                .addEventListener(
                    "input",
                    filterArchivedAssets
                );

        }


        if (archiveTypeFilter) {

            archiveTypeFilter
                .addEventListener(
                    "change",
                    filterArchivedAssets
                );

        }


        if (archiveFacilityFilter) {

            archiveFacilityFilter
                .addEventListener(
                    "change",
                    filterArchivedAssets
                );

        }


        if (clearArchiveFilters) {

            clearArchiveFilters
                .addEventListener(
                    "click",
                    function () {

                        if (archiveSearch) {
                            archiveSearch.value = "";
                        }

                        if (archiveTypeFilter) {
                            archiveTypeFilter.value = "";
                        }

                        if (archiveFacilityFilter) {
                            archiveFacilityFilter.value = "";
                        }


                        filterArchivedAssets();

                    }
                );

        }


        // ========================================
        // DETAIL PAGE TAB FROM QUERY STRING
        // ========================================

        const assetTabs =
            getElement(
                "assetTabs"
            );


        if (assetTabs) {

            const parameters =
                new URLSearchParams(
                    window.location.search
                );


            const requestedTab =
                parameters.get("tab");


            if (requestedTab) {

                const tabButton =
                    document.querySelector(
                        `[data-bs-target="#${requestedTab}"]`
                    );


                if (
                    tabButton &&
                    window.bootstrap
                ) {

                    const tab =
                        bootstrap.Tab
                            .getOrCreateInstance(
                                tabButton
                            );


                    tab.show();

                }

            }

        }

        // ========================================
        // ADD DESKTOP - SHARED USERS
        // ========================================

        document.addEventListener("DOMContentLoaded", function () {

            const addUserButton =
                document.getElementById("addDesktopUserButton");

            const userList =
                document.getElementById("desktopUserList");

            const emptyState =
                document.getElementById("desktopUserEmptyState");


            if (!addUserButton || !userList) {
                return;
            }


            addUserButton.addEventListener(
                "click",
                function () {

                    if (emptyState) {
                        emptyState.style.display = "none";
                    }


                    const row =
                        document.createElement("div");


                    row.className =
                        "desktop-user-row row g-2 align-items-end mb-3";


                    row.innerHTML = `
                <div class="col-md-5">

                    <label class="form-label">
                        User Name
                    </label>

                    <input
                        type="text"
                        name="desktop_user_name"
                        class="form-control"
                        placeholder="Enter user name"
                    >

                </div>


                <div class="col-md-6">

                    <label class="form-label">
                        Email Address
                    </label>

                    <input
                        type="email"
                        name="desktop_user_email"
                        class="form-control"
                        placeholder="firstname.lastname@dhl.com"
                    >

                </div>


                <div class="col-md-1">

                    <button
                        type="button"
                        class="btn btn-outline-danger remove-desktop-user w-100"
                        title="Remove user"
                    >

                        <i class="fa-solid fa-trash"></i>

                    </button>

                </div>
            `;


                    userList.appendChild(row);


                    const removeButton =
                        row.querySelector(
                            ".remove-desktop-user"
                        );


                    removeButton.addEventListener(
                        "click",
                        function () {

                            row.remove();


                            const remainingRows =
                                userList.querySelectorAll(
                                    ".desktop-user-row"
                                );


                            if (
                                remainingRows.length === 0 &&
                                emptyState
                            ) {

                                emptyState.style.display =
                                    "flex";

                            }

                        }
                    );

                }
            );

        });


        // ========================================
        // ADD DESKTOP - ACCESSORIES
        // ========================================

        document.addEventListener("DOMContentLoaded", function () {

            const addAccessoryButton =
                document.getElementById(
                    "addDesktopAccessoryButton"
                );

            const accessoryList =
                document.getElementById(
                    "desktopAccessoryList"
                );

            const emptyState =
                document.getElementById(
                    "desktopAccessoryEmptyState"
                );


            if (
                !addAccessoryButton ||
                !accessoryList
            ) {
                return;
            }


            addAccessoryButton.addEventListener(
                "click",
                function () {

                    if (emptyState) {
                        emptyState.style.display = "none";
                    }


                    const row =
                        document.createElement("div");


                    row.className =
                        "desktop-accessory-row row g-2 align-items-end mb-3";


                    row.innerHTML = `
                <div class="col-md-5">

                    <label class="form-label">
                        Accessory Type
                    </label>

                    <select
                        name="desktop_accessory_type"
                        class="form-select"
                    >

                        <option value="">
                            Select accessory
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

                        <option value="Headset">
                            Headset
                        </option>

                        <option value="Webcam">
                            Webcam
                        </option>

                        <option value="UPS">
                            UPS
                        </option>

                        <option value="AVR">
                            AVR
                        </option>

                        <option value="Speaker">
                            Speaker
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
                        name="desktop_accessory_serial"
                        class="form-control"
                        placeholder="Enter serial number"
                    >

                </div>


                <div class="col-md-1">

                    <button
                        type="button"
                        class="btn btn-outline-danger remove-desktop-accessory w-100"
                        title="Remove accessory"
                    >

                        <i class="fa-solid fa-trash"></i>

                    </button>

                </div>
            `;


                    accessoryList.appendChild(row);


                    const removeButton =
                        row.querySelector(
                            ".remove-desktop-accessory"
                        );


                    removeButton.addEventListener(
                        "click",
                        function () {

                            row.remove();


                            const remainingRows =
                                accessoryList.querySelectorAll(
                                    ".desktop-accessory-row"
                                );


                            if (
                                remainingRows.length === 0 &&
                                emptyState
                            ) {

                                emptyState.style.display =
                                    "flex";

                            }

                        }
                    );

                }
            );
            // ========================================
// INVENTORY IMPORT FILE UI
// ========================================

const inventoryImportForm =
    getElement("inventoryImportForm");

const inventoryFile =
    getElement("inventoryFile");

const inventoryDropZone =
    getElement("inventoryDropZone");

const importFileName =
    getElement("importFileName");

const importFileHelp =
    getElement("importFileHelp");

const importFileIcon =
    getElement("importFileIcon");

const resetImportForm =
    getElement("resetImportForm");

const startImportButton =
    getElement("startImportButton");


function showSelectedImportFile(file) {

    if (!file) {

        setText(
            "importFileName",
            "Choose an Excel file"
        );

        setText(
            "importFileHelp",
            "Click to browse or drag and drop an XLSX workbook"
        );

        if (importFileIcon) {
            importFileIcon.innerHTML =
                '<i class="fa-solid fa-file-arrow-up"></i>';
        }

        inventoryDropZone
            ?.classList
            .remove("has-file");

        return;
    }


    const fileSize =
        file.size / 1024 / 1024;


    setText(
        "importFileName",
        file.name
    );


    setText(
        "importFileHelp",
        `${fileSize.toFixed(2)} MB selected`
    );


    if (importFileIcon) {

        importFileIcon.innerHTML =
            '<i class="fa-solid fa-file-excel"></i>';

    }


    inventoryDropZone
        ?.classList
        .add("has-file");

}


if (inventoryFile) {

    inventoryFile.addEventListener(
        "change",
        function () {

            showSelectedImportFile(
                inventoryFile.files[0]
            );

        }
    );

}


if (inventoryDropZone) {

    [
        "dragenter",
        "dragover"
    ].forEach(function (eventName) {

        inventoryDropZone.addEventListener(
            eventName,
            function (event) {

                event.preventDefault();

                inventoryDropZone
                    .classList
                    .add("is-dragging");

            }
        );

    });


    [
        "dragleave",
        "drop"
    ].forEach(function (eventName) {

        inventoryDropZone.addEventListener(
            eventName,
            function (event) {

                event.preventDefault();

                inventoryDropZone
                    .classList
                    .remove("is-dragging");

            }
        );

    });


    inventoryDropZone.addEventListener(
        "drop",
        function (event) {

            const files =
                event.dataTransfer.files;


            if (!files.length) {
                return;
            }


            const transfer =
                new DataTransfer();


            transfer.items.add(
                files[0]
            );


            inventoryFile.files =
                transfer.files;


            showSelectedImportFile(
                files[0]
            );

        }
    );

}


if (resetImportForm) {

    resetImportForm.addEventListener(
        "click",
        function () {

            window.setTimeout(
                function () {

                    showSelectedImportFile(
                        null
                    );

                },
                0
            );

        }
    );

}


if (
    inventoryImportForm &&
    startImportButton
) {

}

        });

    }

);

// ========================================
// ASSETTRACK ASSISTANT
// ========================================

document.addEventListener(
    "DOMContentLoaded",
    function () {

        const assistantToggle =
            document.getElementById(
                "aiAssistantToggle"
            );

        const assistantPanel =
            document.getElementById(
                "aiAssistantPanel"
            );

        const assistantClose =
            document.getElementById(
                "aiAssistantClose"
            );

        const assistantMessages =
            document.getElementById(
                "aiAssistantMessages"
            );

        const assistantSuggestions =
            document.getElementById(
                "aiAssistantSuggestions"
            );

        const assistantForm =
            document.getElementById(
                "aiAssistantForm"
            );

        const assistantInput =
            document.getElementById(
                "aiAssistantInput"
            );

        const assistantSend =
            document.getElementById(
                "aiAssistantSend"
            );


        if (
            !assistantToggle
            ||
            !assistantPanel
            ||
            !assistantMessages
            ||
            !assistantForm
            ||
            !assistantInput
        ) {
            return;
        }


        let assistantBusy = false;


        // ========================================
        // OPEN / CLOSE
        // ========================================

        function openAssistant() {

            assistantPanel.classList.add(
                "show"
            );

            assistantPanel.setAttribute(
                "aria-hidden",
                "false"
            );

            assistantToggle.setAttribute(
                "aria-expanded",
                "true"
            );

            window.setTimeout(
                function () {

                    assistantInput.focus();

                },
                100
            );

        }


        function closeAssistant() {

            assistantPanel.classList.remove(
                "show"
            );

            assistantPanel.setAttribute(
                "aria-hidden",
                "true"
            );

            assistantToggle.setAttribute(
                "aria-expanded",
                "false"
            );

        }


        assistantToggle.addEventListener(
            "click",
            function () {

                if (
                    assistantPanel.classList.contains(
                        "show"
                    )
                ) {

                    closeAssistant();

                }
                else {

                    openAssistant();

                }

            }
        );


        if (assistantClose) {

            assistantClose.addEventListener(
                "click",
                closeAssistant
            );

        }


        document.addEventListener(
            "keydown",
            function (event) {

                if (
                    event.key === "Escape"
                    &&
                    assistantPanel.classList.contains(
                        "show"
                    )
                ) {

                    closeAssistant();

                }

            }
        );


        // ========================================
        // SCROLL
        // ========================================

        function scrollAssistantToBottom() {

            assistantMessages.scrollTop =
                assistantMessages.scrollHeight;

        }


        // ========================================
        // USER MESSAGE
        // ========================================

        function addUserMessage(message) {

            const messageElement =
                document.createElement(
                    "div"
                );

            messageElement.className =
                "ai-message user";


            const bubble =
                document.createElement(
                    "div"
                );

            bubble.className =
                "ai-message-bubble";

            bubble.textContent =
                message;


            messageElement.appendChild(
                bubble
            );

            assistantMessages.appendChild(
                messageElement
            );

            scrollAssistantToBottom();

        }


        // ========================================
        // ASSISTANT MESSAGE
        // ========================================

        function addAssistantMessage(
            message,
            actionUrl,
            actionLabel
        ) {

            const messageElement =
                document.createElement(
                    "div"
                );

            messageElement.className =
                "ai-message assistant";


            const bubble =
                document.createElement(
                    "div"
                );

            bubble.className =
                "ai-message-bubble";


            const messageText =
                document.createElement(
                    "div"
                );

            messageText.textContent =
                message;


            bubble.appendChild(
                messageText
            );


            if (
                actionUrl
                &&
                actionLabel
            ) {

                const actionLink =
                    document.createElement(
                        "a"
                    );

                actionLink.className =
                    "ai-result-action";

                actionLink.href =
                    actionUrl;


                const actionIcon =
                    document.createElement(
                        "i"
                    );

                actionIcon.className =
                    "fa-solid fa-arrow-up-right-from-square";


                const actionText =
                    document.createElement(
                        "span"
                    );

                actionText.textContent =
                    actionLabel;


                actionLink.appendChild(
                    actionIcon
                );

                actionLink.appendChild(
                    actionText
                );

                bubble.appendChild(
                    actionLink
                );

            }


            messageElement.appendChild(
                bubble
            );

            assistantMessages.appendChild(
                messageElement
            );

            scrollAssistantToBottom();

        }


        // ========================================
        // THINKING INDICATOR
        // ========================================

        function addThinkingMessage() {

            const messageElement =
                document.createElement(
                    "div"
                );

            messageElement.className =
                "ai-message assistant";

            messageElement.id =
                "aiAssistantThinking";


            const bubble =
                document.createElement(
                    "div"
                );

            bubble.className =
                "ai-message-bubble";


            const thinking =
                document.createElement(
                    "div"
                );

            thinking.className =
                "ai-thinking";


            for (
                let index = 0;
                index < 3;
                index++
            ) {

                const dot =
                    document.createElement(
                        "span"
                    );

                dot.className =
                    "ai-thinking-dot";

                thinking.appendChild(dot);

            }


            bubble.appendChild(
                thinking
            );

            messageElement.appendChild(
                bubble
            );

            assistantMessages.appendChild(
                messageElement
            );

            scrollAssistantToBottom();

        }


        function removeThinkingMessage() {

            const thinkingMessage =
                document.getElementById(
                    "aiAssistantThinking"
                );

            if (thinkingMessage) {

                thinkingMessage.remove();

            }

        }


        // ========================================
        // BUSY STATE
        // ========================================

        function setAssistantBusy(
            busy
        ) {

            assistantBusy = busy;

            assistantInput.disabled =
                busy;


            if (assistantSend) {

                assistantSend.disabled =
                    busy;

                assistantSend.innerHTML =
                    busy
                        ? (
                            '<i class="fa-solid '
                            + 'fa-spinner fa-spin">'
                            + "</i>"
                        )
                        : (
                            '<i class="fa-solid '
                            + 'fa-arrow-up">'
                            + "</i>"
                        );

            }

        }


        // ========================================
        // ASK ASSISTANT
        // ========================================

        async function askAssistant(
            question
        ) {

            question =
                (
                    question
                    || ""
                ).trim();


            if (
                !question
                ||
                assistantBusy
            ) {
                return;
            }


            openAssistant();

            addUserMessage(
                question
            );

            assistantInput.value = "";

            setAssistantBusy(
                true
            );

            addThinkingMessage();


            try {

                const response =
                    await fetch(
                        "/api/assistant",
                        {
                            method: "POST",

                            headers: {
                                "Content-Type":
                                    "application/json"
                            },

                            body: JSON.stringify({
                                question:
                                    question
                            })
                        }
                    );


                let result = {};

                try {

                    result =
                        await response.json();

                }
                catch (error) {

                    result = {};

                }


                if (!response.ok) {

                    throw new Error(
                        result.detail
                        ||
                        "The assistant could not process the question."
                    );

                }


                removeThinkingMessage();


                addAssistantMessage(
                    result.answer
                    ||
                    "I could not find an answer.",
                    result.action_url
                    ||
                    "",
                    result.action_label
                    ||
                    ""
                );

            }
            catch (error) {

                removeThinkingMessage();


                addAssistantMessage(
                    error.message
                    ||
                    "The AssetTrack Assistant is unavailable."
                );

            }
            finally {

                setAssistantBusy(
                    false
                );

                assistantInput.focus();

            }

        }


        // ========================================
        // FORM
        // ========================================

        assistantForm.addEventListener(
            "submit",
            function (event) {

                event.preventDefault();

                askAssistant(
                    assistantInput.value
                );

            }
        );


        // ========================================
        // SUGGESTIONS
        // ========================================

        if (assistantSuggestions) {

            assistantSuggestions
                .querySelectorAll(
                    ".ai-suggestion"
                )
                .forEach(
                    function (button) {

                        button.addEventListener(
                            "click",
                            function () {

                                askAssistant(
                                    button.dataset.question
                                );

                            }
                        );

                    }
                );

        }

    }
);