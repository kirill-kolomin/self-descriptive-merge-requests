// Use the caller's Playwright page, session and browser. No additional packages.
const { mkdir } = require("node:fs/promises");
const { dirname } = require("node:path");

/**
 * Capture a visible Playwright locator with a border (red by default). A context locator
 * selects a wider crop, such as the player around an open captions menu.
 */
async function captureComponent(target, path, {
  context = target, padding = 16, mask = [], outlineColor = "#ef2020",
} = {}) {
  const page = target.page();
  const edges = typeof padding === "number"
    ? { top: padding, right: padding, bottom: padding, left: padding }
    : { top: 0, right: 0, bottom: 0, left: 0, ...padding };
  if (context.page() !== page || Object.values(edges).some(n => !Number.isFinite(n) || n < 0)) {
    throw new Error("Use locators on the same page and non-negative padding.");
  }
  await mkdir(dirname(path), { recursive: true });
  await target.waitFor({ state: "visible" });
  await context.scrollIntoViewIfNeeded();
  const viewport = await page.evaluate(async () => {
    await document.fonts.ready;
    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    return { width: innerWidth, height: innerHeight };
  });
  const [box, area] = await Promise.all([target.boundingBox(), context.boundingBox()]);
  if (!box || !area || box.width < 6 || box.height < 6) {
    throw new Error("Choose a visible component with room for an outline.");
  }
  const x = Math.max(0, Math.floor(area.x - edges.left));
  const y = Math.max(0, Math.floor(area.y - edges.top));
  const right = Math.min(viewport.width, Math.ceil(area.x + area.width + edges.right));
  const bottom = Math.min(viewport.height, Math.ceil(area.y + area.height + edges.bottom));
  if (box.x < x || box.y < y || box.x + box.width > right || box.y + box.height > bottom) {
    throw new Error("Component is clipped. Adjust the crop or viewport and retry.");
  }

  const outline = await page.evaluateHandle(({ rect, outlineColor }) => {
    if (!CSS.supports("color", outlineColor)) {
      throw new Error("Choose a color the browser recognizes for the component border.");
    }
    const mark = document.createElement("div");
    mark.setAttribute("aria-hidden", "true");
    Object.assign(mark.style, {
      position: "fixed", pointerEvents: "none", zIndex: "2147483647",
      margin: "0", padding: "0", background: "transparent", inset: "auto",
      boxSizing: "border-box", border: "3px solid " + outlineColor, borderRadius: "6px",
      left: rect.x + "px", top: rect.y + "px", width: rect.width + "px", height: rect.height + "px",
    });
    // A modal dialog sits above every z-index. A manual popover can draw above
    // it without closing the application's existing popovers.
    if (mark.showPopover) mark.popover = "manual";
    (document.fullscreenElement || document.body).append(mark);
    mark.showPopover?.();
    return mark;
  }, { rect: box, outlineColor });
  try {
    return await page.screenshot({
      path, type: "png", mask, caret: "hide",
      clip: { x, y, width: right - x, height: bottom - y },
    });
  } finally {
    await outline.evaluate(mark => mark.remove());
    await outline.dispose();
  }
}

module.exports = { captureComponent };
