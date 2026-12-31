// Saves the GitHub trophies as ink-on-paper SVGs for light and dark mode. If the
// trophy service is down, the script fails and the last good files stay in place.
import fs from "node:fs";

// rank=-%3F hides trophies that have not been earned yet.
const url =
  "https://trophy.ryglcloud.net/?username=CodeByAbi&theme=oldie&no-frame=true&no-bg=true&column=4&rank=-%3F";

const response = await fetch(url, { signal: AbortSignal.timeout(30_000) });
const source = await response.text();
if (!response.ok || !source.includes("<svg") || !source.includes("</svg>")) {
  throw new Error(`Trophy service returned no SVG (HTTP ${response.status}).`);
}
if (/<script|<foreignObject|\son\w+=|(?:href|src)=["'](?!#)/i.test(source)) {
  throw new Error("Trophy SVG contains active or external content. Not saving it.");
}

const luminance = (hex) => {
  const full = hex.length === 3 ? [...hex].map((c) => c + c).join("") : hex;
  const [r, g, b] = full.match(/../g).map((c) => parseInt(c, 16));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};

// Map each tone onto a line between two palette colours, darkest source tone first.
const recolor = (from, to) =>
  source.replace(/#([0-9a-f]{6}|[0-9a-f]{3})\b/gi, (_, hex) => {
    const k = luminance(hex) / 255;
    return "#" + from.map((v, i) => Math.round(v + (to[i] - v) * k).toString(16).padStart(2, "0")).join("");
  });

const INK = [0x17, 0x1b, 0x22];
const PAPER = [0xf5, 0xf4, 0xef];
fs.writeFileSync("profile/trophies-light.svg", recolor(INK, [0xe3, 0xe1, 0xd8]));
fs.writeFileSync("profile/trophies-dark.svg", recolor(PAPER, [0x2f, 0x34, 0x3c]));
console.log("Updated trophies.");
