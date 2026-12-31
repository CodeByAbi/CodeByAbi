// Saves the GitHub trophies in the profile palette, on the shared navy panel. If the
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

const size = source.match(/<svg[^>]*\swidth="(\d+)"[^>]*\sheight="(\d+)"/);
if (!size) throw new Error("Trophy SVG has no readable size.");
const [width, height] = size.slice(1).map(Number);

const luminance = (hex) => {
  const full = hex.length === 3 ? [...hex].map((c) => c + c).join("") : hex;
  const [r, g, b] = full.match(/../g).map((c) => parseInt(c, 16));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};

// Text is white or silver. Cups run from orange to amber, plates are navy.
const color = "#([0-9a-f]{6}|[0-9a-f]{3})\\b";
const trophies = source
  .replace(new RegExp(`(<text[^>]*fill=")${color}`, "gi"), (_, head, hex) =>
    head + (hex === "666" ? "#a7adb4" : "#f5f3ef"))
  .replace(/(<circle[^>]*fill=")#fff\b/gi, "$1#101820")
  .replace(new RegExp(color, "gi"), (match, hex) => {
    if (["#101820", "#a7adb4", "#f5f3ef"].includes(match.toLowerCase())) return match;
    return luminance(hex) < 110 ? "#d62828" : luminance(hex) < 150 ? "#f05a28" : "#f2b544";
  });

const panelWidth = 640;
const pad = 28;
fs.writeFileSync(
  "profile/trophies.svg",
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${panelWidth} ${height + 2 * pad}" width="${panelWidth}" height="${height + 2 * pad}" role="img" aria-label="GitHub trophies"><style>svg{overflow:visible}</style>` +
    `<path d="M0 0H${panelWidth}V${height + 2 * pad}H0z" fill="#101820"/>` +
    `<g transform="translate(${(panelWidth - width) / 2} ${pad})">${trophies.trim()}</g></svg>\n`
);
console.log("Updated trophies.");
