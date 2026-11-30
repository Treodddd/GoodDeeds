document.addEventListener("DOMContentLoaded", () => {
    const fileInput = document.getElementById("image");
    const fileNameLabel = document.getElementById("uploadFileName");
    const previewWrap = document.getElementById("imagePreviewWrap");
    const previewImg = document.getElementById("imagePreview");

    if (!fileInput) return;

    fileInput.addEventListener("change", () => {
        const file = fileInput.files && fileInput.files[0];
        if (!file) return;

        if (fileNameLabel) fileNameLabel.textContent = file.name;

        if (previewWrap && previewImg && file.type.startsWith("image/")) {
            const reader = new FileReader();
            reader.onload = (e) => {
                previewImg.src = e.target.result;
                previewWrap.hidden = false;
            };
            reader.readAsDataURL(file);
        }
    });
});
