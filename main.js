/* ===========================================================
   main.js — shared behaviour across the app
   =========================================================== */

document.addEventListener("DOMContentLoaded", function () {
    // ---- Dark mode toggle ----
    const toggleBtn = document.getElementById("darkModeToggle");
    if (toggleBtn) {
        toggleBtn.addEventListener("click", function () {
            fetch("/toggle-dark-mode", { method: "POST" })
                .then((res) => res.json())
                .then((data) => {
                    document.documentElement.setAttribute(
                        "data-bs-theme",
                        data.dark_mode ? "dark" : "light"
                    );
                })
                .catch(() => {});
        });
    }

    // ---- Auto-dismiss flash messages ----
    document.querySelectorAll(".alert").forEach((alertEl) => {
        setTimeout(() => {
            const alert = bootstrap.Alert.getOrCreateInstance(alertEl);
            if (alert) alert.close();
        }, 6000);
    });
});

/* Small helper: format seconds as mm:ss */
function formatTime(totalSeconds) {
    const m = Math.floor(totalSeconds / 60).toString().padStart(2, "0");
    const s = Math.floor(totalSeconds % 60).toString().padStart(2, "0");
    return `${m}:${s}`;
}
