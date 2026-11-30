document.addEventListener("DOMContentLoaded", () => {
    const modal = document.getElementById("joinSuccessModal");
    if (!modal) return;

    const closeModal = () => {
        modal.hidden = true;
    };

    modal.querySelectorAll("[data-close-modal]").forEach((btn) => {
        btn.addEventListener("click", closeModal);
    });

    modal.addEventListener("click", (e) => {
        if (e.target === modal) closeModal();
    });

    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && !modal.hidden) closeModal();
    });

    // Якщо у flash-повідомленнях є підтвердження участі — показуємо модальне вікно
    const flashes = document.querySelectorAll(".flash-success");
    flashes.forEach((flash) => {
        if (flash.textContent.includes("долучилися")) {
            modal.hidden = false;
        }
    });
});
