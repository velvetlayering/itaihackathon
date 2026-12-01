// City map. The whole SVG is one image for screen readers: the road controls
// and the tables on the page offer the same actions and data in HTML.

import { vanStyle } from "./palette.js";
import { signed, svg } from "./ui.js";

const WIDTH = 1000;
const ROAD_WIDTH = { highway: 7, causeway: 5.5, arterial: 4, local: 2.5 };

// Rough outlines as [lat, lon], only for orientation. Not survey data.
const LAND = [
  // Mainland
  [[25.9, -80.4], [25.9, -80.165], [25.87, -80.17], [25.8465, -80.179], [25.834, -80.179],
   [25.82, -80.184], [25.811, -80.185], [25.801, -80.1842], [25.79, -80.1842],
   [25.785, -80.183], [25.775, -80.1835], [25.7715, -80.187], [25.767, -80.1865],
   [25.759, -80.1875], [25.751, -80.196], [25.746, -80.1995], [25.744, -80.209],
   [25.734, -80.223], [25.7265, -80.23], [25.722, -80.239], [25.712, -80.248],
   [25.68, -80.262], [25.68, -80.4]],
  // Miami Beach
  [[25.9, -80.116], [25.854, -80.1165], [25.8135, -80.1195], [25.79, -80.126],
   [25.78, -80.1278], [25.764, -80.1298], [25.7625, -80.1375], [25.77, -80.1445],
   [25.785, -80.1445], [25.8, -80.1445], [25.813, -80.1425], [25.821, -80.135],
   [25.84, -80.129], [25.85, -80.134], [25.9, -80.134]],
  // Virginia Key
  [[25.747, -80.166], [25.751, -80.157], [25.742, -80.148], [25.732, -80.151],
   [25.733, -80.163]],
  // Venetian Islands, Watson Island, North Bay Village
  [[25.793, -80.167], [25.793, -80.157], [25.788, -80.157], [25.788, -80.167]],
  [[25.789, -80.179], [25.789, -80.172], [25.783, -80.172], [25.783, -80.179]],
  [[25.8505, -80.159], [25.8505, -80.149], [25.8445, -80.149], [25.8445, -80.159]],
];

const AREA_LABELS = [
  ["Biscayne Bay", 25.822, -80.16, "bay-label"],
  ["Downtown", 25.7725, -80.2075],
  ["Brickell", 25.7615, -80.1775, "bay-label"],
  ["Wynwood", 25.8055, -80.2125],
  ["Little Havana", 25.762, -80.2445],
  ["Airport", 25.8035, -80.2625],
  ["Coral Gables", 25.744, -80.2745],
  ["Coconut Grove", 25.7205, -80.2275, "bay-label"],
  ["Virginia Key", 25.7275, -80.157, "bay-label"],
  ["Miami Beach", 25.8035, -80.1545, "bay-label"],
  ["North Beach", 25.8385, -80.1445, "bay-label"],
  ["Little Haiti", 25.832, -80.206],
];

export class CityMap {
  constructor(root, city, onRoadClick) {
    this.root = root;
    this.city = city;
    this.places = new Map(city.places.map((place) => [place.id, place]));
    this.roads = new Map(city.roads.map((road) => [road.id, road]));
    // Benchmark maps join every two places, up to 2080 links. Only the links
    // that matter are drawn; see setVisibleRoads.
    this.isComplete = city.id === "complete-graph";
    this.onRoadClick = onRoadClick;
    this.setProjection();
    root.classList.toggle("plain", city.id !== "miami");

    // Keep <title>, replace everything else.
    for (const node of [...root.children]) if (node.tagName !== "title") node.remove();
    root.setAttribute("viewBox", `0 0 ${WIDTH} ${this.height}`);

    const layer = () => root.appendChild(svg("g"));
    const background = layer();
    this.highlightLayer = layer();
    this.roadLayer = layer();
    this.routeLayer = layer();
    this.roadStateLayer = layer();
    const placeLayer = layer();
    this.hitLayer = layer();
    this.zoneLayer = layer();
    const labelLayer = layer();
    this.vanLayer = layer();
    this.vanNodes = new Map();

    if (city.id === "miami") {
      for (const outline of LAND) {
        const points = outline.map(([lat, lon]) => this.point(lat, lon).join(",")).join(" ");
        background.append(svg("polygon", { class: "land", points }));
      }
      for (const [text, lat, lon, extra = ""] of AREA_LABELS) {
        const [x, y] = this.point(lat, lon);
        labelLayer.append(svg("text", { class: `area-label ${extra}`, x, y, text }));
      }
    }
    if (!this.isComplete) this.setVisibleRoads(new Set(this.roads.keys()));
    for (const place of city.places) {
      const [x, y] = this.placePoint(place.id);
      if (this.isComplete && place.id === "depot") {
        placeLayer.append(
          svg("path", { class: "depot", d: `M${x} ${y - 19}l19 19l-19 19l-19 -19z` }),
        );
      } else {
        placeLayer.append(svg("circle", { class: "junction", cx: x, cy: y, r: 4.5 }));
      }
      if (this.isComplete) {
        const text = place.id === "depot" ? "Depot" : place.id;
        // Labels of places near the right edge go to the left side.
        const onLeft = x > WIDTH - 80;
        labelLayer.append(
          svg("text", { class: "place-label", x: x + (onLeft ? -23 : 23), y: y + 6,
            "text-anchor": onLeft ? "end" : "start", text }),
        );
      }
    }
  }

  /** Draw exactly these roads and make them clickable. */
  setVisibleRoads(roadIds) {
    const lines = [];
    const hits = [];
    for (const roadId of roadIds) {
      const road = this.roads.get(roadId);
      const line = this.roadLine(road);
      const width = this.isComplete ? 2 : ROAD_WIDTH[road.type];
      lines.push(svg("line", { class: "road", "stroke-width": width, ...line }));
      const hit = svg("line", { class: "road-hit", ...line }, svg("title", { text: road.label }));
      hit.addEventListener("click", () => this.onRoadClick(roadId));
      hits.push(hit);
    }
    this.roadLayer.replaceChildren(...lines);
    this.hitLayer.replaceChildren(...hits);
  }

  setProjection() {
    const isMiami = this.city.id === "miami";
    const lats = this.city.places.map((place) => place.lat);
    const lons = this.city.places.map((place) => place.lon);
    const size = Math.max(
      Math.max(...lats) - Math.min(...lats), Math.max(...lons) - Math.min(...lons),
    );
    const pad = isMiami ? 0.0075 : size * 0.08 || 0.01;
    // Other maps always use the full width, because a tall, narrow map would
    // make all labels small. A map of points on one line gets a minimum height.
    const missing = (values, wanted) =>
      isMiami ? 0 : Math.max(0, wanted - (Math.max(...values) - Math.min(...values))) / 2;
    const extraLat = pad + missing(lats, size * 0.4);
    const extraLon = pad + missing(lons, size);
    this.top = Math.max(...lats) + extraLat;
    this.left = Math.min(...lons) - extraLon;
    const bottom = Math.min(...lats) - extraLat;
    const right = Math.max(...lons) + extraLon;
    this.lonFactor = Math.cos((((this.top + bottom) / 2) * Math.PI) / 180);
    this.scale = WIDTH / ((right - this.left) * this.lonFactor);
    this.height = Math.round((this.top - bottom) * this.scale);
  }

  point(lat, lon) {
    return [
      (lon - this.left) * this.lonFactor * this.scale,
      (this.top - lat) * this.scale,
    ];
  }

  placePoint(id) {
    const place = this.places.get(id);
    return this.point(place.lat, place.lon);
  }

  /** Line ends of a road, shifted sideways by `offset`. */
  roadLine(road, offset = 0) {
    const [ax, ay] = this.placePoint(road.a);
    const [bx, by] = this.placePoint(road.b);
    const length = Math.hypot(bx - ax, by - ay) || 1;
    const dx = (-(by - ay) / length) * offset;
    const dy = ((bx - ax) / length) * offset;
    return { x1: ax + dx, y1: ay + dy, x2: bx + dx, y2: by + dy };
  }

  highlight(roadId) {
    const road = this.roads.get(roadId);
    this.highlightLayer.replaceChildren(
      ...(road
        ? ["road-highlight-edge", "road-highlight"].map((name) =>
            svg("line", { class: name, ...this.roadLine(road) }))
        : []),
    );
  }

  /** Parts that change only with events and stops. */
  updateState(state) {
    this.drawRoutes(state);
    this.drawRoadStates(state);
    this.drawZones(state);
  }

  drawRoutes(state) {
    const middle = (state.vans.length - 1) / 2;
    const cases = [];
    const lines = [];
    state.vans.forEach((van, index) => {
      const { color, dash } = vanStyle(index);
      const roadIds = new Set(van.remaining_roads);
      if (van.position.road_id) roadIds.add(van.position.road_id);
      for (const roadId of roadIds) {
        // Each van keeps its own side of the road, so shared roads stay readable.
        const line = this.roadLine(this.roads.get(roadId), (index - middle) * 6);
        cases.push(svg("line", { class: "route-case", ...line }));
        lines.push(
          svg("line", { class: "route", stroke: color, "stroke-dasharray": dash, ...line }),
        );
      }
    });
    this.routeLayer.replaceChildren(...cases, ...lines);
  }

  drawRoadStates(state) {
    const items = [];
    const accidents = new Set(state.accidents);
    for (const roadId of Object.keys(state.jams)) {
      if (state.closed.includes(roadId)) continue;
      const [x, y] = this.roadMiddle(roadId);
      items.push(
        svg("path", { class: "jam-sign", d: `M${x} ${y - 12}l12 21h-24z` }),
        svg("text", { class: "jam-text", x, y: y + 2, text: "!" }),
      );
      if (accidents.has(roadId)) {
        items.push(svg("text", { class: "slow-label", x: x + 15, y: y + 6, text: "Accident" }));
      }
    }
    for (const roadId of state.closed) {
      const [x, y] = this.roadMiddle(roadId);
      const cross = `M${x - 10} ${y - 10}l20 20M${x + 10} ${y - 10}l-20 20`;
      items.push(
        svg("line", { class: "road-closed", ...this.roadLine(this.roads.get(roadId)) }),
        svg("path", { class: "closed-x-back", d: cross }),
        svg("path", { class: "closed-x", d: cross }),
      );
    }
    this.roadStateLayer.replaceChildren(...items);
  }

  roadMiddle(roadId) {
    const { x1, y1, x2, y2 } = this.roadLine(this.roads.get(roadId));
    return [(x1 + x2) / 2, (y1 + y2) / 2];
  }

  drawZones(state) {
    const groups = state.zones.map((zone) => {
      const [x, y] = this.placePoint(zone.id);
      const difference = zone.current - zone.target;
      let shape;
      if (difference > 0) shape = svg("circle", { class: "zone-surplus", cx: x, cy: y, r: 18 });
      else if (difference < 0) {
        shape = svg("rect", { class: "zone-deficit", x: x - 17, y: y - 17, width: 34, height: 34 });
      } else shape = svg("circle", { class: "zone-balanced", cx: x, cy: y, r: 12 });
      const text = svg("text", {
        class: [
          "zone-text",
          difference > 0 && "on-dark",
          Math.abs(difference) > 9 && "long",
        ].filter(Boolean).join(" "),
        x,
        y,
        text: signed(difference),
      });
      return svg("g", { class: "zone" }, shape, text);
    });
    this.zoneLayer.replaceChildren(...groups);
  }

  /** Van positions. Called on every tick, so the elements are reused. */
  updateVans(state, { smooth, snap }) {
    const taken = [];
    state.vans.forEach((van, index) => {
      let node = this.vanNodes.get(van.id);
      if (!node) {
        node = svg(
          "g",
          { class: "van" },
          svg("line", { x1: 0, y1: 0, x2: 0, y2: -24 }),
          svg("circle", { r: 6, fill: vanStyle(index).color }),
          svg("rect", { x: -20, y: -50, width: 40, height: 27, rx: 4,
            fill: vanStyle(index).color }),
          svg("text", { x: 0, y: -36, text: van.id }),
        );
        this.vanNodes.set(van.id, node);
        this.vanLayer.append(node);
      }
      const { from, to, share } = van.position;
      const [ax, ay] = this.placePoint(from);
      const [bx, by] = this.placePoint(to);
      const part = snap ? 0 : share; // reduced motion: stay at the last place
      let x = ax + (bx - ax) * part;
      // At a place, stand on top of the zone symbol and keep its number visible.
      const y = ay + (by - ay) * part - (part === 0 ? 20 : 0);
      while (taken.some(([tx, ty]) => Math.abs(tx - x) < 40 && Math.abs(ty - y) < 26)) x += 42;
      taken.push([x, y]);
      node.classList.toggle("smooth", smooth);
      node.style.transform = `translate(${x}px, ${y}px)`;
    });
  }
}
