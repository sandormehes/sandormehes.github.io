// Optional browser regression suite. Run with Node and Playwright installed.
const assert = require("node:assert/strict");
const path = require("node:path");
const { chromium } = require("playwright");

const root = path.resolve(__dirname, "..");
const origin = "http://localhost";
const pages = ["/", "/music/", "/projects/", "/projects/dead-reference/",
    "/instruments/", "/radio/", "/radio/test-tone/", "/about/"];

async function check(page, route, width) {
    await page.setViewportSize({ width, height: 844 });
    // Hold deferred scripts until the browser has laid out the initial HTML.
    let resume;
    const gate = new Promise(resolve => { resume = resolve; });
    const scripts = "**/assets/js/**";
    await page.route(scripts, async request => {
        await gate;
        await request.fallback();
    });
    const positions = () => page.evaluate(() => ["main", "main section"].map(selector =>
        document.querySelector(selector)?.getBoundingClientRect().top));
    let before;
    try {
        await page.goto(origin + route, { waitUntil: "commit" });
        await page.waitForSelector("footer", { state: "attached" });
        await page.waitForFunction(() => getComputedStyle(document.body).margin === "0px");
        before = await positions();
    } finally {
        resume();
    }
    await page.waitForLoadState();
    await page.unroute(scripts);
    assert.deepEqual(await positions(), before, route + " shifted at " + width);
    if (await page.locator("[data-artwork-slot]").count()) {
        assert(await page.locator("[data-artwork-slot] canvas").isVisible());
    }
    if (width !== 390) return;

    const menu = page.locator(".menu-toggle");
    await menu.press("Enter");
    assert.equal(await page.locator("#site-nav a:visible").count(), 6);
    await page.keyboard.press("Tab");
    assert(await page.locator("#site-nav a:focus-visible").count());
    await page.keyboard.press("Escape");
    assert(await page.locator("#site-nav").isHidden());
    assert(await menu.evaluate(element => element === document.activeElement));

    for (const size of [320, 390, 639, 640, 768, 960, 1440]) {
        await page.setViewportSize({ width: size, height: 844 });
        for (const font of ["100%", "200%"]) {
            const overflow = await page.evaluate(value => {
                document.documentElement.style.fontSize = value;
                return document.documentElement.scrollWidth - innerWidth;
            }, font);
            assert.equal(overflow, 0, route + " overflow at " + size + " / " + font);
        }
    }
}

async function run() {
    const browser = await chromium.launch({ executablePath: process.env.CHROME });
    try {
        const page = await browser.newPage({ reducedMotion: "reduce" });
        await page.route("**/*", request => {
            const url = new URL(request.request().url());
            if (url.origin !== origin) return request.abort();
            const file = url.pathname.endsWith("/") ? url.pathname + "index.html" : url.pathname;
            return request.fulfill({ path: path.join(root, file) });
        });
        for (const route of pages) {
            for (const width of [1440, 390]) await check(page, route, width);
        }
    } finally {
        await browser.close();
    }
}

run().catch(error => {
    console.error(error);
    process.exitCode = 1;
});
