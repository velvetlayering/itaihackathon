// Load of every van over time, up to the deadline. It shows both limits of the
// task at once: the capacity (dashed line) and the deadline (thick line).
// The route sheets hold the same numbers as text.

import { vanStyle } from "./palette.js";
import { number, svg } from "./ui.js";

const WIDTH = 1200;
const LEFT = 62;
const RIGHT = 150;
const TOP = 34;
const ROW = 62;
const BAR = 42;

export function drawTimeline(root, caption, state) {
  if (!state.vans.length) {
    for (const node of [...root.children]) node.remove();
    root.append(svg("title", { id: "timeline-name", text: "No van loads: there are no vans" }));
    root.setAttribute("viewBox", `0 0 ${WIDTH} 10`);
    caption.textContent = "This scenario has no vans, so there are no loads to show.";
    return;
  }
  const horizon = state.scenario.horizon_min;
  const longest = Math.max(state.projection.makespan_min, state.now_min, 1);
  // A far deadline would squeeze the routes, so it can be off the scale.
  const showsDeadline = horizon <= longest * 1.6;
  const end = showsDeadline ? Math.max(horizon, longest) : longest * 1.15;
  const x = (minutes) => LEFT + (minutes / end) * (WIDTH - LEFT - RIGHT);
  const bottom = TOP + state.vans.length * ROW;
  const title =
    root.querySelector("title") ??
    svg("title", { id: "timeline-name" });
  const name = "Load of each van over time";
  if (title.textContent !== name) title.textContent = name; // could be from a 0-van case
  const items = [];

  const stepOptions = [5, 10, 15, 20, 30, 60, 120];
  const tick = stepOptions.find((minutes) => end / minutes <= 9) ?? 120;
  for (let minutes = 0; minutes <= end; minutes += tick) {
    items.push(
      svg("line", { x1: x(minutes), x2: x(minutes), y1: TOP - 6, y2: bottom, stroke: "#d3dfe6" }),
      svg("text", { x: x(minutes), y: 18, "font-size": 15, "text-anchor": "middle",
        text: `${minutes} min` }),
    );
  }

  state.vans.forEach((van, index) => {
    const { color } = vanStyle(index);
    const base = TOP + index * ROW + BAR + 6;
    const y = (load) => base - (load / van.capacity) * BAR;
    items.push(
      svg("text", { x: 8, y: base - 12, "font-size": 20, "font-weight": 800, fill: color,
        style: `fill:${color}`, text: van.id }),
      svg("line", { x1: LEFT, x2: WIDTH - RIGHT, y1: base, y2: base, stroke: "#5d6875" }),
      svg("line", { x1: LEFT, x2: WIDTH - RIGHT, y1: y(van.capacity), y2: y(van.capacity),
        stroke: "#5d6875", "stroke-dasharray": "3 5" }),
    );

    // The load changes when the van arrives at a stop.
    let outline = `M${x(0)} ${base}`;
    let load = 0;
    for (const stop of van.stops) {
      outline += `L${x(stop.arrive_min)} ${y(load)}L${x(stop.arrive_min)} ${y(stop.load_after)}`;
      load = stop.load_after;
    }
    outline += `L${x(van.finish_min)} ${y(load)}L${x(van.finish_min)} ${base}`;
    items.push(
      svg("path", { d: `${outline}Z`, fill: color, "fill-opacity": 0.22 }),
      svg("path", { d: outline, fill: "none", stroke: color, "stroke-width": 3 }),
      svg("text", { x: WIDTH - RIGHT + 12, y: base - 12, "font-size": 16,
        text: van.stops.length ? `ends at ${number(van.finish_min)} min` : "no work" }),
    );
  });

  if (showsDeadline) {
    items.push(
      svg("line", { x1: x(horizon), x2: x(horizon), y1: TOP - 8, y2: bottom, stroke: "#a3161d",
        "stroke-width": 5 }),
    );
  }
  items.push(
    svg("line", { x1: x(state.now_min), x2: x(state.now_min), y1: TOP - 8, y2: bottom,
      stroke: "#102a43", "stroke-width": 2.5, "stroke-dasharray": "7 4" }),
    svg("path", { d: `M${x(state.now_min) - 8} ${TOP - 14}h16l-8 11z`, fill: "#102a43" }),
  );

  root.setAttribute("viewBox", `0 0 ${WIDTH} ${bottom + 8}`);
  // Keep the same <title> node: it names the image.
  if (!title.isConnected) root.append(title);
  for (const node of [...root.children]) if (node !== title) node.remove();
  root.append(...items);

  const deadline = state.scenario.deadline_clock;
  const text =
    "Filled area: scooters on board. Dotted line at the top of each row: capacity of " +
    `${state.vans[0].capacity}. Dashed line with a triangle: current time. ` +
    (showsDeadline
      ? `Thick line: deadline at ${deadline}.`
      : `The deadline at ${deadline} (minute ${number(horizon, 0)}) is beyond this scale.`) +
    " The route sheets list the same stops as text.";
  if (caption.textContent !== text) caption.textContent = text;
}
