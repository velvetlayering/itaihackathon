// Scenario choice in two steps: a group (level) and then one scenario in it.
// One native list with 1000 items would be slow to use without type-ahead.

import { get } from "./api.js";
import { announce, el, showAlert } from "./ui.js";

const DETAIL_DELAY_MS = 300; // arrow keys pass many items before the user stops
const naturalOrder = new Intl.Collator("en", { numeric: true });
const pickers = [];
let scenarios = [];

export async function loadScenarios() {
  scenarios = await get("api/scenarios");
  for (const picker of pickers) picker.refresh();
}

export const isBenchmarkGroup = (group) => group.startsWith("Benchmark");

export class ScenarioPicker {
  /**
   * prefix: ids of the selects are `${prefix}-group` and `${prefix}-scenario`.
   * accepts(scenario) can leave scenarios out; onChange(picker) runs after every
   * change; onDetails(details) gets the data for the newest choice.
   */
  constructor(prefix, { accepts = () => true, onChange = () => {}, onDetails } = {}) {
    this.group = document.getElementById(`${prefix}-group`);
    this.select = document.getElementById(`${prefix}-scenario`);
    this.error = document.getElementById(`${prefix}-scenario-error`);
    this.accepts = accepts;
    this.onChange = onChange;
    this.onDetails = onDetails;
    this.request = 0;
    this.timer = 0;
    this.group.addEventListener("change", () => {
      this.fillScenarios();
      this.changed(true);
    });
    this.select.addEventListener("change", () => this.changed(true));
    pickers.push(this);
  }

  get value() {
    return this.select.value;
  }

  get isBenchmark() {
    return isBenchmarkGroup(this.group.value);
  }

  /** New list from the server. The current choice stays if it still exists. */
  refresh() {
    const items = scenarios.filter(this.accepts);
    const groups = [...new Set(items.map((item) => item.group))];
    const oldGroup = this.group.value;
    const oldValue = this.select.value;
    this.group.replaceChildren(...groups.map((name) => el("option", { value: name, text: name })));
    if (groups.includes(oldGroup)) this.group.value = oldGroup;
    this.fillScenarios(oldValue);
    if (this.select.value !== oldValue) this.changed(false);
  }

  fillScenarios(wanted) {
    let items = scenarios.filter(
      (item) => this.accepts(item) && item.group === this.group.value,
    );
    if (this.isBenchmark) items = items.sort((a, b) => naturalOrder.compare(a.id, b.id));
    this.select.replaceChildren(
      ...items.map((item) => el("option", { value: item.id, text: item.name })),
    );
    const first = items.find((item) => item.id.endsWith("_morning_s11")) ?? items[0];
    const kept = items.find((item) => item.id === wanted) ?? first;
    if (kept) this.select.value = kept.id;
  }

  choose(id) {
    const item = scenarios.find((scenario) => scenario.id === id);
    if (!item) return;
    this.group.value = item.group;
    this.fillScenarios(id);
    this.changed(false);
  }

  changed(byUser) {
    this.onChange(this);
    if (!this.onDetails) return;
    const mine = ++this.request;
    clearTimeout(this.timer);
    this.timer = setTimeout(() => this.loadDetails(mine, byUser), byUser ? DETAIL_DELAY_MS : 0);
  }

  async loadDetails(mine, byUser) {
    const id = this.select.value;
    if (!id) return;
    try {
      const details = await get(`api/scenarios/${encodeURIComponent(id)}`);
      if (mine !== this.request) return; // another scenario was chosen meanwhile
      this.error.hidden = true;
      const message = this.onDetails(details);
      if (byUser && message) announce(message);
    } catch (error) {
      if (mine !== this.request) return;
      console.error(error);
      this.error.textContent = `The details did not load. ${error.message}`;
      this.error.hidden = false;
      showAlert(this.error.textContent);
    }
  }
}
