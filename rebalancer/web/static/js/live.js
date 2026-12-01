// Live simulation view: plan, playback, road events and two-stage replanning.

import { get, post } from "./api.js";
import { CityMap } from "./map.js";
import { vanStyle } from "./palette.js";
import { ScenarioPicker } from "./scenarios.js";
import { drawTimeline } from "./timeline.js";
import {
  announce, announceAuto, clearAlert, clearAutoAnnouncements, el, formData, number,
  reducedMotion, renderTable, runTask, showAlert, svg, watchScrollRegion,
} from "./ui.js";

const $ = (id) => document.getElementById(id);
const TICK_MS = 250;
const REDUCED_TICK_MS = 1000; // at most one visual update per second
const DETOUR_PAUSE_MS = 700; // keeps the detour visible before the full replan
const FINISHED_NOTE = "Work finished. Use Reset to replay.";
const MAJOR = new Set(["closure", "reopening", "accident", "cleared", "uturn", "detour",
  "replan", "finish"]);

let state = null;
let map = null;
let picker = null;
let wantedVans = null;
let officialScore = null; // belongs to the first plan, later answers do not have it
let lastPlanVersion = "";
// Links on a benchmark map. `visibleRoads` only grows until Build plan or Reset, so
// nothing disappears from the map. `plannedRoads` belongs to the current plan.
let visibleRoads = new Set();
let plannedRoads = new Set();
let playing = false;
let timer = 0;
let shownEvents = 0;
let lastSignature = "";
let replanFailed = false;
// Every plan or reset starts a new session. Answers of older ones are ignored.
let session = 0;
// Server calls run one after another, so states always arrive in order.
let queue = Promise.resolve();

// ---------------------------------------------------------------------------
// Setup
// ---------------------------------------------------------------------------

/** Open a scenario, for example a slot of the simulated day. */
export function chooseScenario(id, vans) {
  wantedVans = vans;
  picker.choose(id);
}

/** A benchmark case has its own fleet and no automatic road events. */
function updateFormFields() {
  $("plan-vans-field").hidden = picker.isBenchmark;
  $("plan-events-field").hidden = picker.isBenchmark;
}

/** Show the details of the chosen scenario. Returns a text to announce. */
function showScenario(scenario) {
  let text = `${scenario.description} ${scenario.to_move} scooters are missing in deficit zones. `;
  if (scenario.shared) {
    text += `This case has its own fleet of ${scenario.van_count} vans. `;
  } else {
    text += `Vans work from ${scenario.start_clock} to ${scenario.deadline_clock}. `;
    $("plan-vans").value = String(wantedVans ?? scenario.van_count);
  }
  wantedVans = null;
  $("scenario-summary").textContent = text.trim();
  if (scenario.shared && !scenario.van_count) return "This case has no vans.";
  return scenario.shared
    ? `${scenario.van_count} vans, fixed fleet. Automatic road events are not available. ` +
        "If the plan has trips, you can close roads by hand."
    : `${scenario.van_count} vans suggested. You can change the number of vans.`;
}

export function initLive() {
  picker = new ScenarioPicker("plan", {
    onChange: updateFormFields,
    onDetails: showScenario,
    onClear: () => {
      $("scenario-summary").textContent = "";
    },
  });
  $("plan-form").addEventListener("submit", (event) => {
    event.preventDefault();
    if (validateSeed()) buildPlan();
  });
  $("plan-seed").addEventListener("input", () => {
    if ($("plan-seed").hasAttribute("aria-invalid")) validateSeed(false);
  });
  $("play").addEventListener("click", () => setPlaying(!playing));
  $("step").addEventListener("click", step);
  $("reset").addEventListener("click", reset);
  $("road").addEventListener("change", () => {
    showSelectedRoad();
  });
  // The options wait while the list has focus, so they cannot jump under the user.
  $("road").addEventListener("blur", () => {
    if (state && map.isComplete) updateVisibleRoads();
  });
  $("road-button").addEventListener("click", () => toggleRoad($("road").value));
  reducedMotion.addEventListener("change", () => {
    if (state) drawVans();
    if (playing) schedule();
  });
  document.querySelectorAll("#view-live [data-scroll-region]").forEach(watchScrollRegion);
}

function validateSeed(moveFocus = true) {
  const input = $("plan-seed");
  const error = $("plan-seed-error");
  const valid = input.checkValidity() && input.value !== "";
  error.hidden = valid;
  error.textContent = valid ? "" : "Enter a whole number from 0 to 1000000.";
  if (valid) {
    input.removeAttribute("aria-invalid");
    input.setAttribute("aria-describedby", "plan-seed-help");
  } else {
    input.setAttribute("aria-invalid", "true");
    input.setAttribute("aria-describedby", "plan-seed-help plan-seed-error");
    if (moveFocus) input.focus();
  }
  return valid;
}

async function buildPlan() {
  setPlaying(false);
  const body = formData($("plan-form"), ["vans", "seed"]);
  await runTask($("plan-form"), $("live-results"), {
    running: "Building the plan",
    task: async () => {
      await queue; // let an older playback step finish first
      const plan = await post("api/simulations", body);
      const city = await get(`api/city?scenario_id=${encodeURIComponent(body.scenario_id)}`);
      return { plan, city };
    },
    done: ({ plan, city }) => {
      setPlaying(false);
      startSession();
      officialScore = plan.official_score;
      forgetRoads();
      map = new CityMap($("map"), city, (roadId) => {
        $("road").value = roadId;
        showSelectedRoad();
        toggleRoad(roadId);
      });
      $("map-title").textContent = plan.scenario.shared
        ? `Map of benchmark case ${plan.scenario.id} with depot, stations and van routes`
        : "Map of Miami with zones, roads and van routes";
      $("depot-legend").hidden = !plan.scenario.depot;
      $("m-score-box").hidden = officialScore === null;
      $("score-help").hidden = officialScore === null;
      if (officialScore !== null) $("m-score").textContent = number(officialScore);
      $("m-uncollected-box").hidden = !plan.scenario.to_collect;
      fillRoads(map.isComplete ? [] : city.roads);
      drawVanLegend(plan);
      $("plan-name").textContent =
        `Current plan: ${plan.scenario.name}, ${plan.algorithm}, ${plan.vans.length} vans`;
      $("live-empty").hidden = true;
      $("live-results").hidden = false;
      show(plan, true);
      const { km, makespan_min: minutes } = plan.projection;
      const score = officialScore === null ? "" : `Official score ${number(officialScore)}. `;
      return (
        `${plan.algorithm} plan ready: ${number(km)} kilometres, longest van time ` +
        `${number(minutes)} minutes, ${leftText(plan)}. ${score}Playback is paused.`
      );
    },
  });
}

/** "0 scooters missing", plus "3 not collected" when the case needs collection. */
function leftText({ scenario, projection }) {
  const collect = scenario.to_collect ? `, ${projection.uncollected} not collected` : "";
  return `${projection.missing} scooters missing${collect}`;
}

function startSession() {
  session += 1;
  shownEvents = 0;
  lastSignature = "";
  replanFailed = false;
  clearErrors();
  clearAutoAnnouncements();
  $("log").replaceChildren();
}

// ---------------------------------------------------------------------------
// Server calls
// ---------------------------------------------------------------------------

/** Queue a call for the current simulation. Returns null if it became stale. */
function call(action, body) {
  const mine = session;
  const result = queue.then(async () => {
    if (mine !== session || !state) return null;
    const next = await post(`api/simulations/${state.id}/${action}`, body);
    return mine === session ? next : null;
  });
  queue = result.catch(() => {});
  return result;
}

function fail(error) {
  console.error(error);
  setPlaying(false);
  const message = `${error.message} Playback is paused.`;
  $("live-error").textContent = message;
  $("live-error").hidden = false;
  if (isVisible()) showAlert(message);
}

function clearErrors() {
  $("live-error").hidden = true;
  clearAlert();
}

/** Late answers must not talk over another view. */
const isVisible = () => !$("view-live").hidden;

function say(message, options) {
  if (isVisible()) announce(message, options);
}

function sayAuto(messages) {
  if (isVisible()) announceAuto(messages);
}

// ---------------------------------------------------------------------------
// Playback
// ---------------------------------------------------------------------------

export function pauseLive() {
  setPlaying(false);
  clearAutoAnnouncements();
}

function setPlaying(value) {
  const wasPlaying = playing;
  if (value && state?.finished) say(FINISHED_NOTE);
  playing = value && state !== null && !state.finished;
  $("play").textContent = playing ? "Pause" : "Play";
  clearTimeout(timer);
  if (playing) {
    clearErrors();
    schedule();
  } else if (wasPlaying && state) {
    show(state, true);
  }
}

function schedule() {
  clearTimeout(timer);
  timer = setTimeout(tick, reducedMotion.matches ? REDUCED_TICK_MS : TICK_MS);
}

async function tick() {
  const mine = session;
  const tickMs = reducedMotion.matches ? REDUCED_TICK_MS : TICK_MS;
  try {
    const minutes = (Number($("speed").value) * tickMs) / 1000;
    const next = await call("advance", { minutes });
    // Pause freezes the page: a late answer is kept but shown without motion.
    if (!next) return;
    const messages = show(next, false);
    sayAuto(messages);
    if (next.pending_reoptimise) await finishReplan(true);
  } catch (error) {
    if (mine === session) fail(error);
    return;
  }
  if (mine !== session || !playing) return;
  if (state.finished) {
    setPlaying(false);
  } else {
    schedule();
  }
}

async function step() {
  setPlaying(false);
  clearErrors();
  try {
    const next = await call("advance", { minutes: 1 });
    if (!next) return;
    const messages = show(next, true);
    say(`${next.now_clock}. ${messages.join(" ") || "No new events."}`, { replace: true });
    if (next.pending_reoptimise) await finishReplan(false);
  } catch (error) {
    fail(error);
  }
}

async function reset() {
  setPlaying(false);
  clearErrors();
  if (!state) return;
  try {
    startSession(); // makes every waiting answer stale
    const next = await call("reset");
    if (!next) return;
    forgetRoads(); // only now: after a failed reset, the old roads must stay
    show(next, true);
    say("Simulation reset. Roads closed during the simulation are open again.");
  } catch (error) {
    fail(error);
  }
}

// ---------------------------------------------------------------------------
// Road events
// ---------------------------------------------------------------------------

function fillRoads(roads) {
  const sorted = [...roads].sort((a, b) => a.label.localeCompare(b.label));
  const old = $("road").value;
  $("road").replaceChildren(
    ...sorted.map((road) => el("option", { value: road.id, text: road.label })),
  );
  if (sorted.some((road) => road.id === old)) $("road").value = old;
}

function forgetRoads() {
  lastPlanVersion = "";
  visibleRoads = new Set();
  plannedRoads = new Set();
}

/**
 * Benchmark maps only. The map and the road list always offer the same links:
 * every link that was planned, in use, closed or selected since Build plan or
 * Reset. Links that a van has passed or a replan has dropped stay visible.
 */
function updateVisibleRoads() {
  const version = [session, state.closed.join(), ...state.events
    .filter((event) => ["detour", "replan"].includes(event.kind))
    .map((event) => event.clock + event.message)].join("|");
  if (version !== lastPlanVersion) {
    lastPlanVersion = version;
    plannedRoads = new Set(state.closed);
    for (const van of state.vans) {
      for (const roadId of van.remaining_roads) plannedRoads.add(roadId);
      if (van.position.road_id) plannedRoads.add(van.position.road_id);
    }
    // Before the focus check below, so no link gets lost while the list waits.
    for (const roadId of plannedRoads) visibleRoads.add(roadId);
  }
  const select = $("road");
  // Updated on blur. An empty list is filled at once, so it never looks as if
  // the plan had no trips.
  if (document.activeElement === select && select.options.length) return;

  if (select.value) visibleRoads.add(select.value);
  const shown = visibleRoads;
  // Needed after Reset, when the list still has links from the old session.
  for (const option of [...select.options]) {
    if (!shown.has(option.value)) option.remove();
  }
  const present = new Set([...select.options].map((option) => option.value));
  for (const roadId of shown) {
    if (present.has(roadId)) continue;
    const { label } = map.roads.get(roadId);
    const next = [...select.options].find(
      (option) => map.roads.get(option.value).label.localeCompare(label) > 0,
    );
    select.insertBefore(el("option", { value: roadId, text: label }), next ?? null);
  }
  if (!select.value && select.options.length) select.selectedIndex = 0;
  map.setVisibleRoads(shown);
  updateRoadOptions();
  showSelectedRoad();
}

function roadStatus(roadId) {
  if (state.closed.includes(roadId)) return "closed";
  return roadId in state.jams ? "slow" : "open";
}

function showSelectedRoad() {
  if (!state) return;
  const roadId = $("road").value;
  if (!roadId) {
    $("road-button").setAttribute("aria-disabled", "true");
    $("road-button").textContent = "Close road";
    $("road-state").textContent =
      "There are no roads to close, because the vans have no trips in this plan.";
    map.highlight(null);
    return;
  }
  $("road-button").removeAttribute("aria-disabled");
  const status = roadStatus(roadId);
  $("road-button").textContent = status === "closed" ? "Reopen road" : "Close road";
  $("road-state").textContent = {
    closed: "This road is closed.",
    slow: `Slow traffic: travel takes ${state.jams[roadId]} times longer.`,
    open: "This road is open.",
  }[status];
  map.highlight(roadId);
}

function updateRoadOptions() {
  for (const option of $("road").options) {
    const status = roadStatus(option.value);
    const notes = status === "open" ? [] : [status];
    if (map.isComplete && !plannedRoads.has(option.value)) notes.push("not in current plan");
    const text =
      map.roads.get(option.value).label + (notes.length ? ` (${notes.join(", ")})` : "");
    if (option.textContent !== text) option.textContent = text;
  }
}

async function toggleRoad(roadId) {
  if (!state || !roadId) return;
  clearErrors();
  if (state.finished) {
    say("The work is finished, so road events have no effect. Reset to try again.");
    $("road-state").textContent = "The work is finished. Reset to try road events again.";
    return;
  }
  const action = state.closed.includes(roadId) ? "open" : "close";
  try {
    const next = await call(`roads/${roadId}`, { action, reason: $("reason").value });
    if (!next) return;
    say(show(next, true).join(" "));
    if (next.pending_reoptimise) await finishReplan(false);
  } catch (error) {
    fail(error);
  }
}

/** Stage 2. The detour is already on screen while the optimiser works. */
async function finishReplan(automatic) {
  const mine = session;
  await new Promise((resolve) => setTimeout(resolve, DETOUR_PAUSE_MS));
  if (mine !== session || !state.pending_reoptimise) return;
  let next;
  try {
    replanFailed = false;
    next = await call("reoptimise");
  } catch (error) {
    // The replan is still pending on the server. Play or Step tries it again.
    replanFailed = mine === session;
    if (replanFailed) drawComparison();
    throw error;
  }
  if (!next) return;
  const messages = show(next, true);
  if (automatic) sayAuto(messages);
  else if (messages.length) say(`${messages.join(" ")} ${comparisonText(next)}`);
}

function comparisonText({ comparison }) {
  if (!comparison?.final) return "";
  const { before, final } = comparison;
  return (
    `Total distance changes from ${number(before.km)} to ${number(final.km)} kilometres. ` +
    `${leftText({ scenario: state.scenario, projection: final })}.`
  );
}

// ---------------------------------------------------------------------------
// Drawing
// ---------------------------------------------------------------------------

/**
 * Show a new state. Tables are rebuilt only after events, steps and pauses,
 * not on every tick. Returns the new messages that are worth announcing.
 */
function show(next, force) {
  state = next;
  $("clock").textContent = state.now_clock;
  $("clock-note").textContent = state.finished
    ? FINISHED_NOTE
    : `Deadline ${state.scenario.deadline_clock}`;
  drawVans();

  const messages = appendEvents();
  const signature = [state.events.length, state.closed, state.pending_reoptimise,
    state.finished, Object.keys(state.jams)].join("|");
  if (force || signature !== lastSignature) {
    lastSignature = signature;
    drawDetails();
  } else {
    drawTimeline($("timeline"), $("timeline-caption"), state);
  }
  return messages;
}

function drawVans() {
  const snap = reducedMotion.matches;
  map.updateVans(state, { smooth: playing && !snap, snap });
}

function appendEvents() {
  const fresh = state.events.slice(shownEvents);
  if (!fresh.length) return [];
  shownEvents = state.events.length;
  $("log").append(
    ...fresh.map((event) =>
      el(
        "li",
        { class: MAJOR.has(event.kind) ? "major" : null },
        el("time", { text: event.clock }),
        event.message,
      ),
    ),
  );
  const scroll = $("log-scroll");
  if (document.activeElement !== scroll) scroll.scrollTop = scroll.scrollHeight;
  return fresh
    .filter((event) => MAJOR.has(event.kind) || event.kind === "info")
    .map((event) => event.message);
}

function drawDetails() {
  const { projection } = state;
  $("m-km").textContent = number(projection.km);
  $("m-time").textContent = number(projection.makespan_min);
  $("m-missing").textContent = projection.missing;
  $("m-uncollected").textContent = projection.uncollected;
  map.updateState(state);
  if (map.isComplete) updateVisibleRoads();
  updateRoadOptions();
  showSelectedRoad();
  drawTimeline($("timeline"), $("timeline-caption"), state);
  drawComparison();
  drawAllocation();
  drawUnserved();
  drawRoutes();
  drawZones();
  drawRoads();
}

function drawVanLegend(plan) {
  $("van-legend").replaceChildren(
    ...plan.vans.map((van, index) => {
      const { color, dash } = vanStyle(index);
      return el(
        "li",
        {},
        svg(
          "svg",
          { viewBox: "0 0 64 24", class: "route-sample", "aria-hidden": "true" },
          svg("line", { class: "route", x1: 2, x2: 62, y1: 12, y2: 12, stroke: color,
            "stroke-dasharray": dash }),
        ),
        `${van.id} route`,
      );
    }),
  );
}

function vanTag(index) {
  return el("span", {
    class: "van-tag",
    style: `background:${vanStyle(index).color}`,
    text: state.vans[index].id,
  });
}

function change(before, after, digits, unit) {
  const difference = Number((after - before).toFixed(digits));
  if (!difference) return "no change";
  const size = Math.abs(difference).toFixed(digits);
  return difference > 0 ? `+${size}${unit}, worse` : `−${size}${unit}, better`;
}

function drawComparison() {
  const { comparison } = state;
  if (!comparison) {
    $("replan-text").textContent = "No replan yet. Close a road that a van plans to use.";
    $("replan-table").replaceChildren();
    return;
  }
  const { before, detour, final } = comparison;
  let result = "The detour is active. The full replan is running.";
  if (final) {
    result = comparison.accepted
      ? "The full replan was better, so the vans follow it."
      : "The full replan was not better, so the vans keep the detour.";
  } else if (state.finished) {
    result = "The vans finished with the detour.";
  } else if (replanFailed) {
    result = "The detour is active. The full replan failed. Press Play or Step to retry.";
  }
  $("replan-text").textContent = `${comparison.cause} ${result}`;
  let waiting = state.finished ? "Not run" : "Running";
  if (replanFailed) waiting = "Failed";
  const last = final ?? detour;
  const row = (label, key, digits, unit) => [
    label,
    number(before[key], digits),
    number(detour[key], digits),
    final ? number(final[key], digits) : waiting,
    change(before[key], last[key], digits, unit),
  ];
  renderTable($("replan-table"), {
    caption: "Expected final result",
    columns: [
      { label: "Metric" },
      { label: "Before", number: true },
      { label: "Detour", number: true },
      { label: "After replan", number: true },
      { label: "Change" },
    ],
    rows: [
      row("Distance (km)", "km", 1, " km"),
      row("Longest van time (min)", "makespan_min", 1, " min"),
      row("Missing scooters", "missing", 0, ""),
      ...(state.scenario.to_collect ? [row("Not collected", "uncollected", 0, "")] : []),
    ],
  });
}

function drawAllocation() {
  renderTable($("allocation"), {
    caption: "Zones, status and load of each van",
    columns: [
      { label: "Van" },
      { label: "Zones in visiting order", className: "path" },
      { label: "Now" },
      { label: "Next stop" },
      { label: "Load", number: true },
      { label: "Distance so far (km)", number: true },
    ],
    rows: state.vans.map((van, index) => {
      const next = van.stops.find((stop) => !stop.done);
      const zones = [
        ...new Set(van.stops.filter((stop) => !stop.is_depot).map((stop) => stop.zone_name)),
      ];
      const status = van.status === "done" && !van.stops.length ? "no work" : van.status;
      return [
        vanTag(index),
        zones.join(", ") || "No work",
        `${van.where} (${status})`,
        next ? `${next.zone_name}: ${next.action}` : "None",
        `${van.load} of ${van.capacity}`,
        number(van.km),
      ];
    }),
    empty: "This scenario has no vans.",
  });
}

function drawUnserved() {
  renderTable($("unserved"), {
    caption: "Scooters that the current plan leaves in place",
    columns: [
      { label: "Zone or van" },
      { label: "Scooters", number: true },
      { label: "Type" },
      { label: "Reason" },
    ],
    rows: state.unserved.map((item) => {
      let type = item.amount > 0 ? "Surplus" : "Deficit";
      if (item.low_battery) type = "Low battery, not collected";
      if (item.on_board) type = "On board";
      return [item.name, Math.abs(item.amount), type, item.reason];
    }),
    empty: "The current plan serves all zones.",
  });
}

function drawRoutes() {
  const root = $("routes");
  state.vans.forEach((van, index) => {
    let box = root.querySelector(`[data-van="${van.id}"]`);
    if (!box) {
      box = el("div", { "data-van": van.id });
      root.append(box);
    }
    renderTable(box, {
      caption: `${van.id} route sheet, ends at minute ${number(van.finish_min)}`,
      columns: [
        { label: "Stop" },
        { label: "Zone" },
        { label: "Action" },
        { label: "Path", className: "path" },
        { label: "Drive (min)", number: true },
        { label: "Distance (km)", number: true },
        { label: "Arrival" },
        { label: "Load after", number: true },
        { label: "Status" },
      ],
      rows: van.stops.map((stop, position) => ({
        className: stop.done ? "is-done" : null,
        cells: [
          position + 1,
          stop.zone_name,
          stop.action,
          stop.path.join(", "),
          number(stop.minutes),
          number(stop.km),
          stop.arrive_clock,
          stop.load_after,
          stop.done ? "Done" : "Planned",
        ],
      })),
      empty: `${van.id} has no work in this plan.`,
    });
  });
  for (const box of [...root.children]) {
    if (!state.vans.some((van) => van.id === box.dataset.van)) box.remove();
  }
}

function drawZones() {
  const withCollection = state.scenario.to_collect > 0;
  renderTable($("zones"), {
    caption: "Scooters in each zone now",
    columns: [
      { label: "Zone" },
      { label: "Now", number: true },
      { label: "Target", number: true },
      { label: "Balance" },
      ...(withCollection ? [{ label: "Low battery to collect", number: true }] : []),
    ],
    rows: state.zones.map((zone) => {
      const difference = zone.current - zone.target;
      let balance = "Balanced";
      if (difference > 0) balance = `Surplus ${difference}`;
      if (difference < 0) balance = `Deficit ${-difference}`;
      const row = [zone.name, zone.current, zone.target, balance];
      return withCollection ? [...row, zone.to_collect] : row;
    }),
  });
}

function drawRoads() {
  const label = (roadId) => map.roads.get(roadId).label;
  const slow = Object.entries(state.jams).filter(([roadId]) => !state.closed.includes(roadId));
  renderTable($("roads"), {
    caption: "Roads with a closure or slow traffic",
    columns: [{ label: "Road" }, { label: "State" }],
    rows: [
      ...state.closed.map((roadId) => [label(roadId), "Closed"]),
      ...slow.map(([roadId, factor]) => [
        label(roadId),
        state.accidents.includes(roadId)
          ? `Accident, travel takes ${factor} times longer`
          : `Slow, travel takes ${factor} times longer`,
      ]),
    ],
    empty: "All roads are open, without accidents.",
  });
}
