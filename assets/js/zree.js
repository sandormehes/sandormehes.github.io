"use strict";

// A/B listening: starting a sample pauses the previous one without rewinding it.
const samples = document.querySelectorAll(".samples audio");
for (const sample of samples) {
    sample.addEventListener("play", () => {
        for (const other of samples) {
            if (other !== sample && !other.paused) other.pause();
        }
    });
}

// Keep old bookmarks working after sections move to dedicated pages.
function redirectOldSection() {
    if (document.body.dataset.page !== "home") return false;
    const hash = window.location.hash;
    if (["#one", "#two", "#three", "#four"].includes(hash)) {
        window.location.replace(`archive.html${hash}`);
    } else if (["#music", "#radio", "#instruments", "#projects", "#about"].includes(hash)) {
        window.location.replace(document.getElementById(hash.slice(1)).href);
    } else {
        return false;
    }
    return true;
}

if (!redirectOldSection()) {
    const menu = document.querySelector(".mobile-menu");
    const menuButton = document.querySelector(".menu-toggle");
    const navigation = document.querySelector("#site-nav");
    const mobile = window.matchMedia("(max-width: 639px)");
    const sectionLinks = [...navigation.querySelectorAll("a")].filter(link =>
        link.origin === window.location.origin && link.pathname === window.location.pathname &&
        link.hash && document.getElementById(link.hash.slice(1))
    );

    function closeMenu(returnFocus = false) {
        menu.open = false;
        if (returnFocus) menuButton.focus();
    }

    function markCurrentSection(hash) {
        for (const link of sectionLinks) {
            if (link.hash === hash) link.setAttribute("aria-current", "location");
            else link.removeAttribute("aria-current");
        }
    }

    document.addEventListener("keydown", event => {
        if (event.key === "Escape" && menu.open) closeMenu(true);
    });

    navigation.addEventListener("click", event => {
        const link = event.target.closest("a");
        if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        const section = sectionLinks.includes(link) ? document.getElementById(link.hash.slice(1)) : null;
        closeMenu();
        if (mobile.matches && section) {
            section.setAttribute("tabindex", "-1");
            section.focus({ preventScroll: true });
        }
    });

    mobile.addEventListener("change", () => {
        const navHasFocus = navigation.contains(document.activeElement);
        closeMenu(navHasFocus && mobile.matches);
    });

    window.addEventListener("hashchange", () => {
        if (redirectOldSection()) return;
        markCurrentSection(window.location.hash);
    });

    const sections = [...document.querySelectorAll("main > section[id]")];
    let scrollFrame = 0;

    function updateCurrentSection() {
        scrollFrame = 0;
        let current = sections[0];
        const atBottom = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 3;
        if (atBottom) {
            // Short final sections can share the same scroll position. Preserve
            // the requested destination when its heading is still in view.
            const requested = sections.find(section => `#${section.id}` === window.location.hash);
            const top = requested?.getBoundingClientRect().top;
            current = top >= 0 && top < window.innerHeight ? requested : sections.at(-1);
        } else {
            const readingLine = Math.min(window.innerHeight / 4, 160);
            for (const section of sections) {
                if (section.getBoundingClientRect().top <= readingLine) current = section;
            }
        }
        markCurrentSection(`#${current.id}`);
    }

    function scheduleSectionUpdate() {
        if (!scrollFrame) scrollFrame = window.requestAnimationFrame(updateCurrentSection);
    }

    if (sectionLinks.length && sections.length) {
        window.addEventListener("scroll", scheduleSectionUpdate, { passive: true });
        window.addEventListener("resize", scheduleSectionUpdate);
        window.addEventListener("load", scheduleSectionUpdate);
    }
    markCurrentSection(window.location.hash);
}
