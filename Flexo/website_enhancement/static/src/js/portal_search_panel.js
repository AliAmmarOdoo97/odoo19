document.addEventListener(
    "submit",
    function (ev) {
        const form = ev.target.closest("form.o_portal_search_panel");
        if (!form || !window.location.pathname.startsWith("/my/tasks")) {
            return;
        }
        ev.preventDefault();
        const search = new URL(window.location);
        search.searchParams.set("stage", "all");
        const activeItem = form.querySelector(".dropdown-item.active");
        search.searchParams.set(
            "search_in",
            activeItem?.getAttribute("href")?.replace("#", "") || ""
        );
        const input = form.querySelector('input[name="search"]');
        search.searchParams.set("search", input ? input.value : "");
        window.location.href = search.pathname + "?" + search.searchParams.toString();
    },
    true
);
