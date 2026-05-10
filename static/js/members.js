let deleteUrl = null;

/* ================= GLOBAL CLICK HANDLER ================= */

document.addEventListener("click", function (e) {
    const btn = e.target.closest("button, a");
    if (!btn) return;

    const row = btn.closest("tr");

    /* ================= EDIT (PAGE-BASED NOW) ================= */
    if (btn.classList.contains("edit-btn")) {
        e.preventDefault();
        const memberId = row.dataset.id;
        window.location.href = `/admin/members/edit/${memberId}`;
        return;
    }

    /* ================= EXPAND DETAILS ================= */
    if (btn.classList.contains("expand-btn")) {
        e.preventDefault();
        toggleDetails(row);
        return;
    }

    /* ================= DELETE ================= */
    if (btn.classList.contains("delete-btn")) {
        e.preventDefault();
        deleteUrl = btn.getAttribute("href");
        openDeleteModal();
        return;
    }

    /* ================= LEGACY INLINE EDIT (DISABLED SAFELY) ================= */
    // save-btn / cancel-btn are preserved but intentionally inactive
});

/* ================= DELETE MODAL ================= */

const modal = document.getElementById("deleteModal");
const cancelBtn = document.getElementById("cancelDelete");
const confirmBtn = document.getElementById("confirmDelete");

function openDeleteModal() {
    modal.classList.remove("hidden");
}

function closeDeleteModal() {
    modal.classList.add("hidden");
    deleteUrl = null;
}

cancelBtn?.addEventListener("click", closeDeleteModal);
confirmBtn?.addEventListener("click", () => {
    if (deleteUrl) window.location.href = deleteUrl;
});

/* ================= INLINE ERROR ================= */

function showInlineError(message) {
    const box = document.getElementById("inlineError");
    if (!box) return;

    box.textContent = message;
    box.classList.remove("hidden");

    box.style.animation = "none";
    box.offsetHeight;
    box.style.animation = null;

    setTimeout(() => box.classList.add("hidden"), 4000);
}

/* ================= EXPAND / COLLAPSE LOGIC ================= */

function toggleDetails(mainRow) {
    const detailsRow = mainRow.nextElementSibling;
    if (!detailsRow || !detailsRow.classList.contains("member-details")) return;

    const isOpen = !detailsRow.classList.contains("hidden");

    // Close all others (accordion behavior)
    document.querySelectorAll(".member-details").forEach(row => {
        row.classList.add("hidden");
        row.previousElementSibling?.classList.remove("expanded");
    });

    // Toggle current
    if (!isOpen) {
        detailsRow.classList.remove("hidden");
        mainRow.classList.add("expanded");
    }
}

/* ================= SEARCH FILTER (UPDATED FOR DETAILS ROWS) ================= */

const searchInput = document.getElementById("memberSearch");
const noMembersMsg = document.getElementById("noMembersFound");

searchInput?.addEventListener("input", function () {
    const query = this.value.toLowerCase().trim();
    let visible = 0;

    const rows = document.querySelectorAll(".members-table tbody tr");

    for (let i = 0; i < rows.length; i += 2) {
        const mainRow = rows[i];
        const detailsRow = rows[i + 1];

        const text = (
            mainRow.innerText + " " +
            (detailsRow?.innerText || "")
        ).toLowerCase();

        const match = text.includes(query);

        mainRow.style.display = match ? "" : "none";
        if (detailsRow) detailsRow.style.display = match ? "" : "none";

        if (match) visible++;
    }

    noMembersMsg?.classList.toggle("hidden", visible !== 0);
});

/* ================= ROLE COLOR LOGIC ================= */

function generateRoleColor(text) {
    let hash = 0;
    for (let i = 0; i < text.length; i++) {
        hash = text.charCodeAt(i) + ((hash << 5) - hash);
    }
    const hue = Math.abs(hash) % 360;
    return {
        bg: `hsl(${hue}, 85%, 90%)`,
        fg: `hsl(${hue}, 55%, 35%)`
    };
}

function applyRolePills() {
    document.querySelectorAll(".role-pill").forEach(pill => {
        const role = pill.textContent.trim().toLowerCase();
        pill.className = "view role-pill";
        pill.style.background = "";
        pill.style.color = "";

        if (role === "tech") pill.classList.add("role-tech");
        else if (role === "research") pill.classList.add("role-research");
        else if (role === "lead") pill.classList.add("role-lead");
        else if (role === "event") pill.classList.add("role-event");
        else {
            const c = generateRoleColor(role);
            pill.style.background = c.bg;
            pill.style.color = c.fg;
        }
    });
}

document.addEventListener("DOMContentLoaded", applyRolePills);
