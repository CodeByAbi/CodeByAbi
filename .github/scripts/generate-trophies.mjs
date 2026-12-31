// Saves the GitHub trophies in the profile palette for light and dark mode. If the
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

// Same palette as the themes in generate-stats.mjs.
const themes = {
  light: { ink: "#171B22", mid: "#5B5F67", S: "#E45745", A: "#E6B84A", B: "#2864DC", C: "#43866B" },
  dark: { ink: "#F5F4EF", mid: "#A6A8A6", S: "#EE6D5C", A: "#E6B84A", B: "#6A96F0", C: "#5FAA8C" },
};
const PAPER = "#F5F4EF";
const INK = "#171B22";

// Colour by role: each trophy (a 110 px nested <svg>) takes the accent of its rank.
const recolor = (theme) =>
  source
    .split(/(?=<svg\s+x="\d+"\s+y="\d+"\s+width="110")/)
    .map((block) => {
      const id = block.match(/<linearGradient id="([^"]+)"/)?.[1];
      // SECRET and S, SS, SSS are the top ranks; AA and AAA share the A colour.
      const accent = (id && theme[id[0]]) || theme.mid;
      const roles = {
        "#111": theme.ink, // title
        "#666": theme.mid, // rank name and points
        "#8E8680": accent, // progress bar
        "#FFF": PAPER, // disc behind the rank letter
        "#4D4D4D": INK, // rank letter
        "#535353": theme.mid, // laurel
        "#AFAFAF": accent, // second, smaller cup
      };
      return block
        .replace(/(<stop[^>]*stop-color=")#[0-9a-f]{3,6}"/gi, `$1${accent}"`)
        .replace(/(fill=")(#[0-9a-f]{3,6})"/gi, (match, start, hex) => {
          const colour = roles[hex.toUpperCase()];
          return colour ? `${start}${colour}"` : match;
        })
        // Long rank names overrun the 110 px cell and get clipped, so squeeze them to fit.
        .replace(/(<text [^>]*y="85"[^>]*)>([^<]{20,})</g, '$1 textLength="106" lengthAdjust="spacingAndGlyphs">$2<');
    })
    .join("");

for (const [name, theme] of Object.entries(themes)) {
  fs.writeFileSync(`profile/trophies-${name}.svg`, recolor(theme));
}
console.log("Updated trophies.");
