"use strict";

// Keep the ordinary YouTube link available when embeds or scripts are blocked.
for (const link of document.querySelectorAll(".video-example a[data-embed]")) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = "Load video";
    button.setAttribute("aria-label", "Load video: " + link.textContent);
    button.addEventListener("click", () => {
        const frame = document.createElement("iframe");
        frame.title = link.textContent;
        frame.allowFullscreen = true;
        frame.src = link.dataset.embed;
        button.replaceWith(frame);
        frame.focus();
    }, { once: true });
    link.before(button);
}
