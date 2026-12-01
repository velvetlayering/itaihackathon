// Benchmark, fleet size and full-day views.

import { get, post } from "./api.js";
import { chooseScenario, setScenarios } from "./live.js";
import { barChart, el, formData, listNames, number, renderTable, runTask } from "./ui.js";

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

export function fillScenarioSelects(scenarios) {
  for (const id of ["benchmark-scenario", "fleet-scenario"]) {
    const select = $(id);
    const keep = select.value;
    select.replaceChildren(
      ...scenarios.map((s) => el("option", { value: s.id, text: s.name })),
    );
    if (scenarios.some((s) => s.id === keep)) select.value = keep;
  }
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
  onSubmit("benchmark-form", "benchmark-results", ["runs"], "api/benchmark",
    "Running all algorithms, up to about 40 seconds", showBenchmark);
  onSubmit("fleet-form", "fleet-results", [], "api/fleet",
    "Planning for 2 to 5 vans, up to about 40 seconds", showFleet);
  onSubmit("day-form", "day-results", ["scooters", "vans", "seed"], "api/day",
    "Simulating four time slots, about 10 seconds",
    (data, body) => showDay(data, body, openLive), loadDayScenarios);
}

// ---------------------------------------------------------------------------

function showBenchmark({ scenario, results }) {
  const km = (r) => Number(number(r.best_km));
  const winner = lowest(results, km, (r) => r.algorithm);
  const missing = results.filter((r) => r.best_missing > 0);
  const note = missing.length
    ? ` Incomplete plans: ${listNames(missing.map((r) => r.algorithm))}. Their distance is ` +
      "not directly comparable."
    : " All best plans are complete.";
  $("benchmark-results").replaceChildren(
    el("h3", { text: scenario.name }),
    tableBox({
      caption: "Plans without road events",
      columns: [
        { label: "Algorithm" },
        { label: "Runs", number: true },
        { label: "Missing, best", number: true },
        { label: "Distance, best (km)", number: true },
        { label: "Longest van time, best (min)", number: true },
        { label: "Distance, mean ± std (km)", number: true },
        { label: "Missing, mean", number: true },
        { label: "Runtime, mean (s)", number: true },
      ],
      rows: results.map((r) => [
        r.algorithm,
        r.runs,
        r.best_missing,
        number(r.best_km),
        number(r.best_makespan_min),
        `${number(r.mean_km)} ± ${number(r.std_km)}`,
        number(r.mean_missing),
        number(r.mean_runtime_s, 2),
      ]),
    }),
    el(
      "div",
      { class: "charts" },
      barChart({
        caption: `Total distance of the best plan, in km. Shortest: ${winner}.${note}`,
        name: `Bar chart of total distance by algorithm. Shortest: ${winner}.`,
        bars: results.map((r) => ({
          label: r.algorithm,
          value: r.best_km,
          text: number(r.best_km),
        })),
      }),
      barChart({
        caption: "Longest van time of the best plan, in minutes.",
        name:
          "Bar chart of the longest van time by algorithm. Shortest: " +
          `${lowest(results, (r) => Number(number(r.best_makespan_min)), (r) => r.algorithm)}.`,
        bars: results.map((r) => ({
          label: r.algorithm,
          value: r.best_makespan_min,
          text: number(r.best_makespan_min),
        })),
      }),
    ),
    tableBox({
      caption: "Simulation of each best plan with the scripted road events",
      columns: [
        { label: "Algorithm" },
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
        r.events_missing,
        number(r.events_km),
        number(r.events_makespan_min),
        r.events_on_time ? "Yes" : "No",
        r.replans,
        r.accepted_replans,
        number(r.max_replan_s, 2),
      ]),
    }),
  );
  return `Benchmark finished. Shortest distance: ${winner}.${note}`;
}

// ---------------------------------------------------------------------------

function showFleet({ scenario, results }) {
  const complete = results.find((r) => r.missing === 0);
  const summary = complete
    ? `${complete.van_count} vans are the smallest fleet with a complete on-time plan.`
    : "No complete on-time plan was found for 2 to 5 vans.";
  const label = (r) => `${r.van_count} vans`;
  $("fleet-results").replaceChildren(
    el("h3", { text: scenario.name }),
    el("p", {
      class: "summary",
      text:
        `${summary} Distances are comparable only between fleets with the same number of ` +
        "missing scooters.",
    }),
    tableBox({
      caption: "Best plan for each fleet size",
      columns: [
        { label: "Vans available" },
        { label: "Vans used", number: true },
        { label: "Missing scooters", number: true },
        { label: "Distance (km)", number: true },
        { label: "Longest van time (min)", number: true },
      ],
      rows: results.map((r) => [
        r.van_count, r.used_vans, r.missing, number(r.km), number(r.makespan_min),
      ]),
    }),
    el(
      "div",
      { class: "charts" },
      barChart({
        caption: "Missing scooters. Zero means that all deficits are covered.",
        name: `Bar chart of missing scooters by fleet size. ${summary}`,
        bars: results.map((r) => ({ label: label(r), value: r.missing, text: `${r.missing}` })),
      }),
      barChart({
        caption: "Total distance, in km.",
        name:
          "Bar chart of total distance by fleet size. Values: " +
          `${results.map((r) => `${label(r)} ${number(r.km)} km`).join(", ")}.`,
        bars: results.map((r) => ({ label: label(r), value: r.km, text: number(r.km) })),
      }),
      barChart({
        caption: "Longest van time, in minutes.",
        name:
          "Bar chart of the longest van time by fleet size. Values: " +
          `${results.map((r) => `${label(r)} ${number(r.makespan_min)} min`).join(", ")}.`,
        bars: results.map((r) => ({
          label: label(r), value: r.makespan_min, text: number(r.makespan_min),
        })),
      }),
    ),
  );
  return `Fleet comparison finished. ${summary}`;
}

// ---------------------------------------------------------------------------

/** The slots of this day are new scenarios. Load them before showing buttons. */
async function loadDayScenarios(data) {
  try {
    const scenarios = await get("api/scenarios");
    setScenarios(scenarios);
    fillScenarioSelects(scenarios);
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
          text: "The slots could not be loaded. Simulate the day again to open them.",
        }),
  );
  return `Day finished. ${summary}`;
}
