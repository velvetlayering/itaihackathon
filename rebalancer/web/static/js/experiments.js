// Benchmark, fleet size and full-day views.

import { get, post } from "./api.js";
import { chooseScenario } from "./live.js";
import { loadScenarios, ScenarioPicker } from "./scenarios.js";
import {
  barChart, el, formData, listNames, number, renderTable, runTask, showAlert,
} from "./ui.js";

const $ = (id) => document.getElementById(id);
const capital = (text) => text[0].toUpperCase() + text.slice(1);

/** Names of all items with the lowest value, so ties are not hidden. */
function lowest(items, value, name) {
  const best = Math.min(...items.map(value));
  return listNames(items.filter((item) => value(item) === best).map(name));
}

function tableBox(spec) {
  const box = el("div");
  renderTable(box, spec);
  return box;
}

function onSubmit(formId, resultsId, numeric, path, running, showResults, prepare) {
  const form = $(formId);
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const body = formData(form, numeric);
    runTask(form, $(resultsId), {
      running,
      task: async () => {
        const data = await post(path, body);
        return prepare ? prepare(data) : data;
      },
      done: (data) => showResults(data, body),
    });
  });
}

export function initExperiments(openLive) {
  new ScenarioPicker("benchmark");
  // This case has no vans to copy, so it cannot get a larger fleet.
  new ScenarioPicker("fleet", { accepts: (item) => item.id !== "edge_no_fleet" });
  $("saved-level").addEventListener("change", showSavedLevel);

  onSubmit("benchmark-form", "benchmark-results", ["runs"], "api/benchmark",
    "Running all algorithms. Hard cases with 5 runs can take several minutes", showBenchmark);
  onSubmit("fleet-form", "fleet-results", [], "api/fleet",
    "Planning for 2 to 5 vans. Hard cases can take several minutes", showFleet);
  onSubmit("day-form", "day-results", ["scooters", "vans", "seed"], "api/day",
    "Simulating four time slots, about 10 seconds",
    (data, body) => showDay(data, body, openLive), loadDayScenarios);
}

// ---------------------------------------------------------------------------

function showBenchmark({ scenario, baselines, results }) {
  const { shared } = scenario;
  const value = (r) => Number(number(shared ? r.best.score : r.best.km));
  const winner = lowest(results, value, (r) => r.algorithm);
  const goal = shared ? "Lowest official score" : "Shortest distance";
  const missing = results.filter((r) => r.best.missing > 0);
  let note = "";
  if (!shared) {
    note = missing.length
      ? ` Incomplete plans: ${listNames(missing.map((r) => r.algorithm))}. Their distance is ` +
        "not directly comparable."
      : " All best plans are complete.";
  }

  const columns = [{ label: "Method" }, { label: "Runs", number: true }];
  if (shared) {
    columns.push(
      { label: "Official score, best", number: true },
      { label: "Official score, mean ± std", number: true },
    );
  } else {
    columns.push({ label: "Distance, mean ± std (km)", number: true });
  }
  columns.push({ label: "Missing, best run", number: true });
  if (scenario.to_collect) columns.push({ label: "Not collected, best run", number: true });
  columns.push(
    { label: "Distance, best run (km)", number: true },
    { label: "Longest van time, best run (min)", number: true },
    { label: "Runtime, mean (s)", number: true },
  );
  const rows = [
    ...baselines.map((b) => [
      b.name, 1, number(b.score), "Not applicable", b.missing,
      ...(scenario.to_collect ? [b.uncollected] : []),
      number(b.km), number(b.makespan_min), number(b.runtime_s, 2),
    ]),
    ...results.map((r) => [
      r.algorithm,
      r.runs,
      ...(shared
        ? [number(r.best.score), `${number(r.mean_score)} ± ${number(r.std_score)}`]
        : [`${number(r.mean_km)} ± ${number(r.std_km)}`]),
      r.best.missing,
      ...(scenario.to_collect ? [r.best.uncollected] : []),
      number(r.best.km),
      number(r.best.makespan_min),
      number(r.mean_runtime_s, 2),
    ]),
  ];

  const bars = results.map((r) => ({
    label: r.algorithm,
    value: shared ? r.best.score : r.best.km,
    text: number(shared ? r.best.score : r.best.km),
  }));
  const reference = baselines.find((b) => b.name.startsWith("Greedy"));
  if (reference) {
    bars.unshift({
      label: reference.name, value: reference.score, text: number(reference.score),
      pattern: true,
    });
  }
  const omitted = shared
    ? ' The chart leaves out "Do nothing", because its score would hide the other bars. ' +
      "The table includes it."
    : "";
  const metric = shared ? "Official score" : "Total distance in km";
  const summary = `${goal} of our three algorithms: ${winner}.${note}`;
  const timeWinner = lowest(
    results, (r) => Number(number(r.best.makespan_min)), (r) => r.algorithm,
  );

  const parts = [
    el("h3", { text: scenario.name }),
    tableBox({
      caption: shared
        ? "Official results. A lower score is better"
        : "Plans without road events",
      columns,
      rows,
    }),
    el(
      "div",
      { class: "charts" },
      barChart({
        caption: `${metric} of the best plan; lower is better. ${summary}${omitted}`,
        name: `Bar chart: ${metric.toLowerCase()} by method. ${summary}${omitted}`,
        bars,
      }),
      barChart({
        caption: "Longest van time of the best plan, in minutes.",
        name: `Bar chart: longest van time by algorithm. Shortest: ${timeWinner}.`,
        bars: results.map((r) => ({
          label: r.algorithm,
          value: r.best.makespan_min,
          text: number(r.best.makespan_min),
        })),
      }),
    ),
  ];
  if (results.every((r) => r.events)) {
    parts.push(
      tableBox({
        caption: "Simulation of each best plan with the scripted road events",
        columns: [
          { label: "Method" },
          { label: "Missing", number: true },
          { label: "Distance (km)", number: true },
          { label: "Longest van time (min)", number: true },
          { label: "On time" },
          { label: "Full replans", number: true },
          { label: "Accepted", number: true },
          { label: "Slowest replan (s)", number: true },
        ],
        rows: results.map((r) => [
          r.algorithm,
          r.events.missing,
          number(r.events.km),
          number(r.events.makespan_min),
          r.events.on_time ? "Yes" : "No",
          r.events.replans,
          r.events.accepted_replans,
          number(r.events.max_replan_s, 2),
        ]),
      }),
    );
  }
  $("benchmark-results").replaceChildren(...parts);
  return `Benchmark finished. ${summary}`;
}

// ---------------------------------------------------------------------------

let saved = null;

/** Results of `python -m rebalancer suite`. A new run takes too long for a page. */
export async function loadSavedResults() {
  try {
    ({ summary: saved } = await get("api/benchmark/summary"));
  } catch (error) {
    console.error(error);
    const message = `The saved results did not load. ${error.message}`;
    $("saved-note").textContent = message;
    if (!$("view-benchmark").hidden) showAlert(message);
    return;
  }
  if (!saved) {
    $("saved-note").textContent =
      'There are no saved results yet. Run "python -m rebalancer suite", then reload the page.';
    return;
  }
  $("saved-note").textContent =
    `${saved.cases} cases, one run per method with seed ${saved.seed}. Computed earlier with ` +
    `${saved.workers} parallel processes, so these runtimes are longer than in a single run. ` +
    '"Best or tied" counts the cases where a method has the lowest score of all five methods.';
  const levels = [...new Set(saved.groups.map((group) => group.level))];
  $("saved-level").replaceChildren(
    ...levels.map((level) =>
      el("option", { value: level, text: level === "all" ? "All levels" : capital(level) }),
    ),
  );
  $("saved-level-field").hidden = false;
  showSavedLevel();
}

function showSavedLevel() {
  const level = $("saved-level").value;
  const groups = saved.groups.filter((group) => group.level === level);
  const name = level === "all" ? "All levels" : capital(level);
  renderTable($("saved-table"), {
    caption:
      `${name}, ${groups[0].cases} cases: mean values per case. Unavoidable missing ` +
      `scooters (lower bound): ${number(groups[0].mean_unavoidable_unmet, 2)}`,
    columns: [
      { label: "Method" },
      { label: "Official score", number: true },
      { label: "Missing", number: true },
      { label: "Not collected", number: true },
      { label: "Distance (km)", number: true },
      { label: "Longest van time (min)", number: true },
      { label: "Runtime (s)", number: true },
      { label: "Best or tied (cases)", number: true },
    ],
    rows: groups.map((group) => [
      group.name,
      number(group.mean_score),
      number(group.mean_unmet, 2),
      number(group.mean_uncollected, 2),
      number(group.mean_km),
      number(group.mean_max_van_minutes),
      number(group.mean_runtime_s, 2),
      group.best_or_tied,
    ]),
  });
}

// ---------------------------------------------------------------------------

function showFleet({ scenario, results }) {
  const complete = results.find((r) => r.missing === 0 && r.uncollected === 0);
  const summary = complete
    ? `${complete.van_count} vans are the smallest fleet with a complete on-time plan.`
    : "No complete on-time plan was found for 2 to 5 vans. Some cases do not have enough scooters.";
  const label = (r) => `${r.van_count} vans`;
  const chart = (title, read, unit = "", digits = 1) =>
    barChart({
      caption: title,
      name:
        `Bar chart by fleet size. ${title} ` +
        `${results.map((r) => `${label(r)}: ${number(read(r), digits)}${unit}`).join(", ")}.`,
      bars: results.map((r) => ({
        label: label(r), value: read(r), text: number(read(r), digits),
      })),
    });
  $("fleet-results").replaceChildren(
    el("h3", { text: scenario.name }),
    el("p", {
      class: "summary",
      text:
        `${scenario.shared ? "What-if fleets, not official scores. " : ""}${summary} ` +
        "Distances are comparable only between plans that leave the same work undone.",
    }),
    tableBox({
      caption: "Best plan for each fleet size",
      columns: [
        { label: "Vans available" },
        { label: "Vans used", number: true },
        { label: "Missing scooters", number: true },
        ...(scenario.to_collect ? [{ label: "Not collected", number: true }] : []),
        { label: "Distance (km)", number: true },
        { label: "Longest van time (min)", number: true },
      ],
      rows: results.map((r) => [
        r.van_count,
        r.used_vans,
        r.missing,
        ...(scenario.to_collect ? [r.uncollected] : []),
        number(r.km),
        number(r.makespan_min),
      ]),
    }),
    el(
      "div",
      { class: "charts" },
      chart("Missing scooters. Zero means that all deficits are covered.", (r) => r.missing, "", 0),
      chart("Total distance, in km.", (r) => r.km, " km"),
      chart("Longest van time, in minutes.", (r) => r.makespan_min, " min"),
    ),
  );
  return `Fleet comparison finished. ${summary}`;
}

// ---------------------------------------------------------------------------

const SLOTS_FAILED = "The slots could not be loaded. Simulate the day again to open them.";

/** The slots of this day are new scenarios. Load them before showing buttons. */
async function loadDayScenarios(data) {
  try {
    await loadScenarios();
    return { ...data, canOpen: true };
  } catch (error) {
    console.error(error);
    return { ...data, canOpen: false };
  }
}

function showDay({ reports, canOpen }, body, openLive) {
  const sum = (key) => reports.reduce((total, report) => total + report[key], 0);
  const trips = sum("trips");
  const withVans = sum("lost_with_rebalancing");
  const without = sum("lost_without_rebalancing");
  const summary =
    `Lost trips out of ${trips}: ${withVans} with rebalancing and ${without} without it.`;

  $("day-results").replaceChildren(
    el("h3", { text: `Result with ${body.vans} vans` }),
    el("p", {
      class: "summary",
      text: `${summary} A trip is lost when its zone has no free scooter.`,
    }),
    el(
      "div",
      { class: "charts" },
      barChart({
        caption: "Lost trips over the whole day.",
        name: `Bar chart of lost trips. ${summary}`,
        bars: [
          { label: "With rebalancing", value: withVans, text: `${withVans}` },
          { label: "Without vans", value: without, text: `${without}`, pattern: true },
        ],
      }),
    ),
    tableBox({
      caption: "Every time slot of the day",
      columns: [
        { label: "Slot" },
        { label: "Vans work" },
        { label: "Trip requests", number: true },
        { label: "Lost, with rebalancing", number: true },
        { label: "Lost, without vans", number: true },
        { label: "Imbalance before", number: true },
        { label: "Imbalance after", number: true },
        { label: "Distance (km)", number: true },
        { label: "Longest van time (min)", number: true },
        { label: "Accidents", number: true },
      ],
      rows: reports.map((r) => [
        capital(r.slot),
        r.window,
        r.trips,
        r.lost_with_rebalancing,
        r.lost_without_rebalancing,
        r.imbalance_before,
        r.imbalance_after,
        number(r.actual_km),
        number(r.makespan_min),
        r.accidents,
      ]),
    }),
    el("p", {
      class: "help",
      text:
        "Imbalance is the sum of all surpluses and deficits, so moving one scooter lowers it " +
        "by 2. Morning results are equal because the vans start working after the morning trips.",
    }),
    el("h3", { text: "Open a slot in the live simulation" }),
    canOpen
      ? el(
          "div",
          { class: "slot-buttons" },
          ...reports.map((report) => {
            const button = el("button", { type: "button", text: `Open ${report.slot}` });
            button.addEventListener("click", () => {
              chooseScenario(report.scenario_id, body.vans);
              openLive();
            });
            return button;
          }),
        )
      : el("p", {
          class: "error",
          text: SLOTS_FAILED,
        }),
  );
  return `Day finished. ${summary}${canOpen ? "" : ` ${SLOTS_FAILED}`}`;
}
