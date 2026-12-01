// Start of the page and switching between the four views.

import { get } from "./api.js";
import { fillScenarioSelects, initExperiments } from "./experiments.js";
import { initLive, pauseLive, setScenarios } from "./live.js";
import { clearAlert, showAlert } from "./ui.js";

const SITE = "Scooter Rebalancing Miami";
const VIEWS = ["live", "benchmark", "fleet", "day"];
let current = "live";

function showView(view, moveFocus) {
  if (view !== current) {
    clearAlert();
    if (current === "live") pauseLive();
  }
  current = view;
  for (const name of VIEWS) document.getElementById(`view-${name}`).hidden = name !== view;
  for (const link of document.querySelectorAll("nav a[data-view]")) {
    if (link.dataset.view === view) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  const heading = document.getElementById(`${view}-title`);
  document.title = `${heading.textContent} - ${SITE}`;
  if (moveFocus) {
    window.scrollTo(0, 0);
    heading.focus({ preventScroll: true });
  }
}

function readHash(moveFocus) {
  const hash = location.hash.slice(1);
  // Other anchors, such as #main of the skip link, must not change the view.
  if (VIEWS.includes(hash)) showView(hash, moveFocus);
  else if (hash === "") showView("live", moveFocus);
}

window.addEventListener("hashchange", () => readHash(true));

initLive();
initExperiments(() => {
  location.hash = "live";
});
readHash(false);

try {
  const scenarios = await get("api/scenarios");
  setScenarios(scenarios);
  fillScenarioSelects(scenarios);
} catch (error) {
  showAlert(`${error.message} Then reload the page.`);
}
