// Shared interface helpers: elements, announcements, tables, charts, long runs.

const SVG_NS = "http://www.w3.org/2000/svg";

/** Create an HTML element. `text` is set as plain text, so it is always safe. */
export function el(tag, attributes = {}, ...children) {
  return fill(document.createElement(tag), attributes, children);
}

export function svg(tag, attributes = {}, ...children) {
  return fill(document.createElementNS(SVG_NS, tag), attributes, children);
}

function fill(node, attributes, children) {
  for (const [name, value] of Object.entries(attributes)) {
    if (value === undefined || value === null || value === false) continue;
    if (name === "text") node.textContent = value;
    else node.setAttribute(name, value === true ? "" : value);
  }
  node.append(...children.filter((child) => child !== null && child !== undefined));
  return node;
}

export const number = (value, digits = 1) => value.toFixed(digits);

/** +4, −4 or 0, with a real minus sign. */
export function signed(value) {
  if (value > 0) return `+${value}`;
  return value < 0 ? `−${Math.abs(value)}` : "0";
}

export const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

// ---------------------------------------------------------------------------
// Announcements for screen readers
// ---------------------------------------------------------------------------

const AUTO_GAP_MS = 5000;
let statusTimer = 0;
let waiting = [];
let autoMessages = [];
let autoTimer = 0;
let lastAuto = -AUTO_GAP_MS;

/**
 * Announce the result of a user action. Messages that arrive together are
 * joined. With `replace`, the new message drops the waiting ones (quick steps).
 */
export function announce(message, { replace = false } = {}) {
  if (!message) return;
  if (replace) waiting = [];
  if (!waiting.includes(message)) waiting.push(message);
  clearTimeout(statusTimer);
  const status = document.getElementById("status");
  status.textContent = "";
  statusTimer = setTimeout(() => {
    status.textContent = waiting.join(" ");
    waiting = [];
  }, 120);
}

/** Announce automatic events: at most one combined message every 5 seconds. */
export function announceAuto(messages) {
  if (!messages.length) return;
  autoMessages.push(...messages);
  if (autoTimer) return;
  const wait = Math.max(0, lastAuto + AUTO_GAP_MS - performance.now());
  autoTimer = setTimeout(() => {
    const text =
      autoMessages.length <= 3
        ? autoMessages.join(" ")
        : `${autoMessages.length} road updates. Latest: ${autoMessages.at(-1)} See the event log.`;
    clearAutoAnnouncements();
    lastAuto = performance.now();
    announce(text);
  }, wait);
}

export function clearAutoAnnouncements() {
  clearTimeout(autoTimer);
  autoTimer = 0;
  autoMessages = [];
}

export function showAlert(message) {
  document.getElementById("alert").textContent = message;
}

export function clearAlert() {
  document.getElementById("alert").textContent = "";
}

// ---------------------------------------------------------------------------
// Scroll containers: they need a tab stop only while they really overflow
// ---------------------------------------------------------------------------

function updateScrollRegion(region) {
  const overflows =
    region.scrollWidth > region.clientWidth + 1 || region.scrollHeight > region.clientHeight + 1;
  if (overflows) {
    // A group, not a region: many landmarks would make navigation harder.
    region.setAttribute("role", "group");
    region.setAttribute("aria-label", region.dataset.label);
    region.setAttribute("tabindex", "0");
  } else if (document.activeElement !== region) {
    for (const name of ["role", "aria-label", "tabindex"]) region.removeAttribute(name);
  }
}

const resizeObserver = new ResizeObserver((entries) => {
  for (const entry of entries) {
    const region = entry.target.closest("[data-scroll-region]");
    if (region) updateScrollRegion(region);
  }
});

export function watchScrollRegion(region) {
  resizeObserver.observe(region);
  for (const child of region.children) resizeObserver.observe(child);
}

// ---------------------------------------------------------------------------
// Tables
// ---------------------------------------------------------------------------

/**
 * Show a table inside `container`. The scroll wrapper is reused, so updates do
 * not move the keyboard focus.
 * columns: [{ label, number?, className? }], the first one is the row header.
 * rows: arrays of text or nodes, or { cells, className }.
 */
export function renderTable(container, { caption, columns, rows, empty = "No data." }) {
  let wrap = container.querySelector(":scope > .table-wrap");
  if (!wrap) {
    wrap = el("div", { class: "table-wrap", "data-scroll-region": true });
    container.replaceChildren(wrap);
  }
  wrap.dataset.label = caption;
  if (!rows.length) {
    if (wrap.textContent !== empty) wrap.replaceChildren(el("p", { text: empty }));
    updateScrollRegion(wrap);
    return;
  }

  const cellClass = (column) =>
    [column.number && "number", column.className].filter(Boolean).join(" ") || null;
  const head = el(
    "tr",
    {},
    ...columns.map((c) => el("th", { scope: "col", class: cellClass(c), text: c.label })),
  );
  const body = rows.map((row) => {
    const cells = Array.isArray(row) ? row : row.cells;
    return el(
      "tr",
      { class: row.className },
      ...cells.map((cell, index) =>
        el(
          index ? "td" : "th",
          { scope: index ? null : "row", class: cellClass(columns[index]) },
          cell instanceof Node ? cell : String(cell),
        ),
      ),
    );
  });
  const table = el(
    "table",
    {},
    el("caption", { text: caption }),
    el("thead", {}, head),
    el("tbody", {}, ...body),
  );
  if (!updateInPlace(wrap.querySelector("table"), table)) {
    const { scrollTop, scrollLeft } = wrap;
    wrap.replaceChildren(table);
    wrap.scrollTop = scrollTop;
    wrap.scrollLeft = scrollLeft;
  }
  watchScrollRegion(wrap);
  updateScrollRegion(wrap); // the caption can change without a new size
}

/**
 * Copy only the changed cells into the old table, so a screen reader does not
 * lose its place. Returns false when the tables have different shapes.
 */
function updateInPlace(oldTable, newTable) {
  if (!oldTable || oldTable.rows.length !== newTable.rows.length) return false;
  const oldRows = [...oldTable.rows];
  const newRows = [...newTable.rows];
  if (oldRows.some((row, i) => row.cells.length !== newRows[i].cells.length)) return false;
  if (oldTable.caption.textContent !== newTable.caption.textContent) {
    oldTable.caption.textContent = newTable.caption.textContent;
  }
  oldRows.forEach((row, i) => {
    if (row.className !== newRows[i].className) row.className = newRows[i].className;
    [...row.cells].forEach((cell, j) => {
      const fresh = newRows[i].cells[j];
      if (cell.innerHTML !== fresh.innerHTML) cell.replaceChildren(...fresh.childNodes);
    });
  });
  return true;
}

// ---------------------------------------------------------------------------
// Bar charts. The data table next to each chart holds the same numbers.
// ---------------------------------------------------------------------------

let chartCount = 0;

/**
 * bars: [{ label, value, text, pattern? }]. Bars always start at zero.
 * `name` describes the chart and its main message for screen readers.
 */
export function barChart({ caption, name, bars }) {
  const id = `chart-${++chartCount}`;
  const rowHeight = 46;
  const left = 190;
  const width = 600;
  const barSpace = width - left - 100;
  const height = bars.length * rowHeight + 8;
  const max = Math.max(...bars.map((bar) => bar.value), 0) || 1;
  const chart = svg(
    "svg",
    { viewBox: `0 0 ${width} ${height}`, role: "img", "aria-labelledby": id },
    svg("title", { id, text: name }),
    svg(
      "defs",
      {},
      svg(
        "pattern",
        { id: `${id}-hatch`, width: 9, height: 9, patternUnits: "userSpaceOnUse",
          patternTransform: "rotate(45)" },
        svg("rect", { width: 9, height: 9, fill: "#fff" }),
        svg("rect", { width: 4, height: 9, fill: "#0b4f5c" }),
      ),
    ),
    svg("line", { x1: left, x2: left, y1: 0, y2: height, stroke: "#102a43", "stroke-width": 2 }),
  );
  bars.forEach((bar, index) => {
    const y = index * rowHeight + 8;
    const size = (bar.value / max) * barSpace;
    chart.append(
      svg("text", { x: left - 10, y: y + 20, "text-anchor": "end", "font-size": 17,
        text: bar.label }),
      svg("rect", { x: left, y, width: size, height: 30, stroke: "#0b4f5c", "stroke-width": 2,
        fill: bar.pattern ? `url(#${id}-hatch)` : "#0b4f5c" }),
      svg("text", { x: left + size + 8, y: y + 21, "font-size": 18, "font-weight": 700,
        text: bar.text }),
    );
  });
  return el("figure", { class: "chart" }, chart, el("figcaption", { text: caption }));
}

/** "A and B" or "A, B and C", used to name ties honestly. */
export function listNames(names) {
  return names.length < 2
    ? names.join("")
    : `${names.slice(0, -1).join(", ")} and ${names.at(-1)}`;
}

// ---------------------------------------------------------------------------
// Long runs
// ---------------------------------------------------------------------------

/**
 * Run `task` for a form: guards against repeats, shows progress, announces the
 * start, the end and errors. The button stays focusable the whole time.
 */
export async function runTask(form, results, { running, task, done }) {
  const button = form.querySelector("button[type=submit]");
  if (button.getAttribute("aria-disabled") === "true") return;
  const state = form.querySelector("[data-run-state]");
  const label = button.textContent;
  const startedAt = performance.now();

  clearAlert();
  button.setAttribute("aria-disabled", "true");
  button.textContent = "Running…";
  results.setAttribute("aria-busy", "true");
  const note = el("span", { text: running });
  state.replaceChildren(note, el("progress", { "aria-label": running }));
  announce(running);
  const reminder = setInterval(() => announce("Still running."), 60000);

  try {
    const message = done(await task());
    const seconds = number((performance.now() - startedAt) / 1000);
    state.replaceChildren(el("span", { text: `Finished in ${seconds} s.` }));
    announce(message);
  } catch (error) {
    console.error(error);
    const hadResults = results.childElementCount > 0 && !results.hidden;
    const old = hadResults ? " The results below are from the previous run." : "";
    state.replaceChildren(
      el("span", { class: "error", text: `The run failed. ${error.message}${old}` }),
    );
    showAlert(`${error.message} To retry, use "${label}" again.`);
  } finally {
    clearInterval(reminder);
    results.removeAttribute("aria-busy");
    button.removeAttribute("aria-disabled");
    button.textContent = label;
  }
}

/**
 * Read a form as JSON. Checkboxes become booleans, listed fields numbers.
 * Hidden fields are left out, so the server uses its defaults.
 */
export function formData(form, numeric = []) {
  const data = {};
  for (const field of form.elements) {
    if (!field.name || field.closest("[hidden]")) continue;
    if (field.type === "checkbox") data[field.name] = field.checked;
    else data[field.name] = numeric.includes(field.name) ? Number(field.value) : field.value;
  }
  return data;
}
