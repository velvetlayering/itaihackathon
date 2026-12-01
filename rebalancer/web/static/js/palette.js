// Each colour has at least 4.5:1 contrast on white, so white text on it is
// readable too. Every van also has its own dash pattern and a label, so colour
// is never the only cue.
export const VAN_STYLES = [
  { color: "#0072B2", dash: "none" },
  { color: "#C04F00", dash: "14 7" },
  { color: "#007A5A", dash: "3 7" },
  { color: "#AA3377", dash: "16 6 3 6" },
  { color: "#7A4B00", dash: "8 5" },
];

export function vanStyle(index) {
  return VAN_STYLES[index % VAN_STYLES.length];
}
