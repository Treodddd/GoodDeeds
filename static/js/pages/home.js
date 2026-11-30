
document.addEventListener("DOMContentLoaded", () => {
    const cards = document.querySelectorAll(".category-card, .initiative-card, .step-card");

    if (!("IntersectionObserver" in window)) return;

    const observer = new IntersectionObserver((entries, currentObserver) => {
        entries.forEach((entry) => {
            if (entry.isIntersecting) {
                entry.target.classList.add("is-visible");
                currentObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.12 });

    cards.forEach((card) => {
        card.classList.add("reveal");
        observer.observe(card);
    });
});
