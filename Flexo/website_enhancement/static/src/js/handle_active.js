document.addEventListener("DOMContentLoaded", function () {
    const urlParams = new URLSearchParams(window.location.search);
    let stageValue = urlParams.get("stage");
    const tabLinks = document.querySelectorAll(".custom_tabs .custom_tab_link");
    if (!stageValue && tabLinks.length) {
        stageValue = tabLinks[0].getAttribute("data-stage");
    }
    tabLinks.forEach(function (link) {
        if (link.getAttribute("data-stage") === stageValue) {
            link.classList.add("active");
        } else {
            link.classList.remove("active");
        }
    });
});
