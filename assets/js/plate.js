"use strict";
// Plate III. The homepage animates and section headers render a single pose.
(() => {
    const slot = document.querySelector("[data-artwork-slot]");
    const figure = slot || document.querySelector("[data-artwork]");
    const page = slot ? document.body.dataset.page : "home";
    const radio = page === "radio",
        strings = page === "instruments",
        cuts = page === "project";
    const music = page === "music",
        projects = page === "projects";
    if (!figure) return;
    const caption = figure.querySelector("[data-artwork-caption]");
    const motion = figure.querySelector("[data-artwork-toggle]");
    const canvas = document.createElement("canvas");
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    if (!window.ResizeObserver || (!slot && (!motion || !caption || !window.IntersectionObserver))) return;
    if (slot) {
        canvas.setAttribute("aria-hidden", "true");
        slot.append(canvas);
    } else {
        canvas.className = "artwork-frame";
        canvas.setAttribute("aria-label", "A fine silver grid tilts into bright ridges and dark folds.");
        canvas.setAttribute("role", "img");
        figure.prepend(canvas);
    }
    const reduced = matchMedia("(prefers-reduced-motion: reduce)");
    let clock = radio ? 7 : cuts ? 22 : music ? 13 : projects ? 37 : 0,
        playing = !reduced.matches,
        visible = false,
        frame = 0,
        last = 0;
    // Each mode specifies two spatial indices, amplitude and initial phase.
    const waves = [
        [1, 2, 0.644, 0.06],
        [2, 1, 0.3444, 2.95],
        [3, 1, 0.3648, 0.58],
        [2, 3, 0.216, 2.25],
        [4, 2, 0.1196, 0.78],
        [1, 1, 0.19, 0.28],
        [3, 3, 0.0774, 2.65],
        [5, 1, 0.0736, 0.24],
    ];
    const grids = new Map();
    function basis(n) {
        if (grids.size > 6) grids.clear();
        if (!grids.has(n))
            grids.set(
                n,
                Array.from({ length: 6 }, (_, m) =>
                    Float64Array.from({ length: n + 1 }, (_, i) => Math.sin((Math.PI * i * m) / n)),
                ),
            );
        return grids.get(n);
    }
    // Heights and projected coordinates are reused across frames.
    let cache;
    function mesh(nx, ny) {
        if (cache && cache.nx === nx && cache.ny === ny) return cache;
        const field = () => new Float32Array((nx + 1) * (ny + 1));
        return (cache = { nx, ny, x: field(), y: field(), z: field(), h: field(), light: field() });
    }
    const amps = new Float64Array(waves.length);
    function lineOpacity(light, vertical, edge) {
        if (music) return 0.25 + 0.69 * light;
        if (projects) return light * (vertical ? 0.67 : 1.25);
        if (strings) return vertical ? 0.18 : 0.23 + light * 0.63;
        if (radio && !vertical) return 0.24 + light * 0.72;
        return edge ? 0.59 : light * (vertical ? 1 : 0.54);
    }

    function draw() {
        const width = canvas.clientWidth,
            height = canvas.clientHeight;
        if (!width || !height) return;
        const dpr = Math.min(2, window.devicePixelRatio || 1);
        if (canvas.width !== Math.round(width * dpr) || canvas.height !== Math.round(height * dpr)) {
            canvas.width = Math.round(width * dpr);
            canvas.height = Math.round(height * dpr);
        }
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, width, height);
        const area = !slot && window.innerWidth >= 960 ? width * 0.87 : width;
        const scale = slot ? Math.min(width / 4.65, height / 2.92) : Math.min(area / 4.48, height / 3.38);
        const cx = width - area * 0.5,
            cy = height * 0.51;
        const nx = music
            ? 280
            : slot
              ? Math.max(1, Math.min(256, Math.round(width * 0.48)))
              : Math.max(88, Math.min(216, Math.round(scale * 1.35)));
        const ny = music ? 78 : projects ? 94 : strings ? 66 : radio ? 84 : Math.round(nx * 0.65);
        const stride = nx + 1;
        const { x, y, z, h, light } = mesh(nx, ny);
        const sx = basis(nx),
            sy = basis(ny);
        const coeff = waves.map(([m, n, amplitude, phase]) => {
            const frequency = (m / 1.49) ** 2 + n * n;
            return amplitude * Math.cos(phase + clock * 0.019 * frequency);
        });
        const angle = radio ? -0.16 : cuts ? -0.64 : 0.39 + 0.038 * Math.sin(clock * 0.064);
        const ca = Math.cos(angle),
            sa = Math.sin(angle);
        const tilt = radio ? 0.24 : cuts ? 0.63 : 0.47,
            rise = Math.sqrt(1 - tilt * tilt);
        for (let j = 0; j <= ny; j++) {
            for (let k = 0; k < waves.length; k++) amps[k] = coeff[k] * sy[waves[k][1]][j];
            for (let i = 0; i <= nx; i++) {
                const idx = j * stride + i;
                let v = 0;
                for (let k = 0; k < waves.length; k++) v += amps[k] * sx[waves[k][0]][i];
                if (music) {
                    // Wrap the plate around a central aperture. Both ends meet at zero displacement.
                    const theta = (2 * Math.PI * i) / nx;
                    const r = 0.22 + (0.76 * j) / ny;
                    h[idx] = v;
                    x[idx] = width * (0.5 + 0.47 * r * Math.cos(theta));
                    y[idx] = height * (0.5 + 0.39 * r * Math.sin(theta) - 0.22 * v);
                    continue;
                }
                if (projects) {
                    const u = i / nx,
                        t = j / ny;
                    h[idx] = v;
                    x[idx] = width * (0.035 + 0.56 * u + 0.034 * (t - 0.5));
                    y[idx] = height * (0.48 + 0.42 * (t - 0.5) - 0.28 * v + 0.14 * Math.sin(2 * Math.PI * u));
                    continue;
                }
                if (strings) {
                    const u = i / nx,
                        t = j / ny;
                    v =
                        Math.sin(Math.PI * u) *
                        (0.58 * Math.sin(4 * Math.PI * u) * Math.sin(Math.PI * t) +
                            0.26 * Math.sin(7 * Math.PI * u) * Math.sin(2 * Math.PI * t));
                    x[idx] = width * (0.02 + 0.96 * u);
                    y[idx] = height * (0.5 + (t - 0.5) * 0.32 - 0.57 * v);
                    h[idx] = v;
                    continue;
                }
                h[idx] = v;
                const a = 3.22 * (i / nx - 0.5),
                    b = 2.16 * (j / ny - 0.5),
                    d = sa * a + ca * b;
                z[idx] = rise * d + tilt * v;
                const f = (scale * 7) / (7 + z[idx]);
                x[idx] = cx + (ca * a - sa * b) * f;
                y[idx] = cy + (tilt * d - rise * v) * f;
                if (radio) {
                    x[idx] = cx + ((x[idx] - cx) * width) / (scale * 4.14);
                    y[idx] = cy + ((y[idx] - cy) * height) / (scale * 2.68);
                }
                if (cuts) {
                    x[idx] = cx + ((x[idx] - cx) * width) / (scale * 5.55);
                    y[idx] = cy + ((y[idx] - cy) * height) / (scale * 3.42);
                }
            }
        }
        // Approximate the local normal with centred differences. Grazing light
        // follows the curvature of the metal rather than a fixed screen gradient.
        for (let j = 0; j <= ny; j++)
            for (let i = 0; i <= nx; i++) {
                const k = j * stride + i;
                const u = ((h[k + (i < nx)] - h[k - (i > 0)]) * nx) / (i && i < nx ? 6.44 : 3.22);
                const v =
                    ((h[k + (j < ny) * stride] - h[k - (j > 0) * stride]) * ny) / (j && j < ny ? 4.32 : 2.16);
                const inv = 1 / Math.sqrt(1 + u * u + v * v);
                const rim = 1 - Math.min(1, Math.abs(tilt - rise * (sa * u + ca * v)) * inv);
                const spec = Math.max(0, (0.72 - 0.48 * u + 0.5 * v) * inv);
                light[k] = Math.min(1, 0.17 + 0.36 * rim ** 3 + 0.63 * spec ** 9 + 0.13 * (1 - z[k]));
            }
        function line(start, step, count, edge, vertical) {
            if (music && vertical) return;
            if (strings && vertical && start % 16) return;
            const interval = edge ? count : slot ? 12 : 16;
            ctx.lineWidth = edge ? 0.72 : vertical ? 0.56 : 0.48;
            for (let a = 0; a < count; a += interval) {
                const b = Math.min(count, a + interval);
                const l = light[start + ((a + b) >> 1) * step];
                const opacity = lineOpacity(l, vertical, edge);
                ctx.strokeStyle = "rgba(226,229,232," + opacity + ")";
                ctx.beginPath();
                for (let t = a; t <= b; t++) {
                    const k = start + t * step;
                    if (cuts) {
                        const band = Math.floor((y[k] / height) * 16);
                        const offset = Math.sin(band * 17) * width * 0.075;
                        if (a === t || Math.floor((y[k - step] / height) * 16) !== band)
                            ctx.moveTo(x[k] + offset, y[k]);
                        else ctx.lineTo(x[k] + offset, y[k]);
                    } else ctx.lineTo(x[k], y[k]);
                }
                ctx.stroke();
            }
        }
        function renderMesh() {
            for (let j = 0; j <= ny; j++) line(j * stride, 1, nx, !j || j === ny, false);
            for (let i = 0; i <= nx; i++) line(i, stride, ny, !i || i === nx, true);
        }
        renderMesh();
        if (projects) {
            ctx.translate(width, height);
            ctx.scale(-1, -1);
            renderMesh();
        }
    }
    // Only the homepage schedules animation. Preserve the pose while paused.
    function tick(now) {
        if (now - last >= 40) {
            if (last) clock += Math.min(0.1, (now - last) / 1000);
            last = now;
            draw();
        }
        frame = requestAnimationFrame(tick);
    }

    function sync() {
        cancelAnimationFrame(frame);
        last = 0;
        if (reduced.matches) playing = false;
        motion.disabled = reduced.matches;
        motion.textContent = reduced.matches ? "Motion reduced" : playing ? "Motion on" : "Motion off";
        motion.setAttribute("aria-pressed", String(playing));
        if (playing && visible && !document.hidden) frame = requestAnimationFrame(tick);
    }

    new ResizeObserver(draw).observe(canvas);
    if (slot) return;
    draw();
    figure.querySelector(".hero-fallback").hidden = true;
    caption.textContent = "Plate III";
    motion.hidden = false;
    motion.setAttribute("aria-label", "Artwork motion");
    motion.addEventListener("click", () => {
        playing = !playing;
        sync();
    });
    reduced.addEventListener("change", sync);
    document.addEventListener("visibilitychange", sync);
    new IntersectionObserver(([entry]) => {
        visible = entry.isIntersecting;
        sync();
    }).observe(canvas);
    sync();
})();
