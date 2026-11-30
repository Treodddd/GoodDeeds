document.addEventListener("DOMContentLoaded", () => {
    const items = document.querySelectorAll(".value-card, .team-card, .mission-card");
    if (!("IntersectionObserver" in window)) return;

    const observer = new IntersectionObserver((entries, obs) => {
        entries.forEach((entry) => {
            if (entry.isIntersecting) {
                entry.target.classList.add("is-visible");
                obs.unobserve(entry.target);
            }
        });
    }, { threshold: 0.12 });

    items.forEach((item) => {
        item.classList.add("reveal");
        observer.observe(item);
    });
});
