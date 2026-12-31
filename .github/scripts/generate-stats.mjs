
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const username = "CodeByAbi";
const token = process.env.GITHUB_TOKEN;
const timezone = "Asia/Jakarta";

// Repositories that hold a copy of someone else's project. Their code would
// otherwise be counted as mine in the language breakdown.
const vendoredRepositories = new Set(["Agent-Ops"]);

// Notebook size is mostly saved output such as plots, so it says little about code.
const ignoredLanguages = new Set(["Jupyter Notebook"]);

const palette = {
  navy: "#101820", graphite: "#252a30", steel: "#4a525b", silver: "#a7adb4",
  iron: "#727a83", white: "#f5f3ef", red: "#d62828", orange: "#f05a28", amber: "#f2b544",
};
const ramp = ["red", "orange", "amber", "silver", "iron", "steel"].map((name) => palette[name]);
const slant = 0.207; // same cut as the hero and the pipeline

// Outlined Mona Sans, produced by build-identity.py. GitHub blocks web fonts in
// README images, so text is drawn as paths to match the hero and the pipeline.
const glyphs = JSON.parse(
  fs.readFileSync(new URL("./glyphs.json", import.meta.url), "utf8")
);

function getLocalDate(date = new Date()) {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: timezone,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(date);

  const values = Object.fromEntries(
    parts
      .filter((part) => part.type !== "literal")
      .map((part) => [part.type, part.value])
  );

  return `${values.year}-${values.month}-${values.day}`;
}

function shiftDate(dateString, offset) {
  const [year, month, day] = dateString.split("-").map(Number);
  const date = new Date(Date.UTC(year, month - 1, day + offset));
  return date.toISOString().slice(0, 10);
}

function escapeXml(value) {
  return String(value).replace(/[<>&"']/g, (char) => ({
    "<": "&lt;",
    ">": "&gt;",
    "&": "&amp;",
    '"': "&quot;",
    "'": "&apos;",
  })[char]);
}

function sumLast(n, recentDays) {
  return recentDays.slice(-n).reduce((sum, day) => sum + day.contributionCount, 0);
}

function createTypesetter() {
  const defs = new Map();
  const measure = (text, size, style = "r") =>
    [...text].reduce((w, c) => w + (glyphs[style][c] ?? glyphs[style]["?"])[0], 0) * size / 1000;

  const draw = (text, x, y, size, fill, style = "r", anchor = "start") => {
    const offset = { start: 0, middle: 0.5, end: 1 }[anchor] * measure(text, size, style);
    let cursor = 0;
    let uses = "";
    for (const char of text) {
      const [advance, outline] = glyphs[style][char] ?? glyphs[style]["?"];
      if (outline) {
        const id = `${style}${char.codePointAt(0)}`;
        defs.set(id, outline);
        uses += `<use href="#${id}" x="${cursor}"/>`;
      }
      cursor += advance;
    }
    return `<g transform="translate(${(x - offset).toFixed(1)} ${y}) scale(${size / 1000})" fill="${fill}">${uses}</g>`;
  };

  const renderDefs = () =>
    `<defs>${[...defs].map(([id, d]) => `<path id="${id}" d="${d}"/>`).join("")}</defs>`;

  return { draw, measure, renderDefs };
}

function toWeeks(days) {
  const weeks = [];
  for (let end = days.length; end > 0; end -= 7) {
    const week = days.slice(Math.max(0, end - 7), end);
    weeks.unshift({ start: week[0].date, count: sumLast(7, week) });
  }
  return weeks;
}

const plural = (n, word) => `${word}${n === 1 ? "" : "s"}`;

function slab(x, y, width, height, fill) {
  const k = height * slant;
  return `<path d="M${(x + k).toFixed(1)} ${y.toFixed(1)}h${width.toFixed(1)}l${(-k).toFixed(1)} ${height.toFixed(1)}h${(-width).toFixed(1)}z" fill="${fill}"/>`;
}

export function renderActivity({ days, total, activeDays, longestStreak, languages }) {
  const { navy, graphite, steel, silver, white, red, orange } = palette;
  const { draw, measure, renderDefs } = createTypesetter();
  const W = 1200;
  const H = 640;
  const PAD = 48;
  const inner = W - 2 * PAD;
  const baseline = 380;
  const plotHeight = 140;
  const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const parts = [
    `<path d="M0 0H${W}V${H}H0z" fill="${navy}"/>`,
    `<path d="M0 0H${W}V170H0z" fill="${graphite}"/>`,
  ];

  // Headline figures. The yearly total leads; the rest support it.
  const facts = [
    [total, `${plural(total, "contribution")} in a year`, PAD],
    [sumLast(90, days), "in the last 90 days", 440],
    [activeDays, `active ${plural(activeDays, "day")}`, 720],
    [longestStreak, "longest streak, in days", 930],
  ];
  facts.forEach(([value, label, x], i) => {
    parts.push(draw(value.toLocaleString("en-US"), x, 100, i === 0 ? 86 : 54, i === 0 ? red : white, "b"));
    parts.push(draw(label, x, 138, 21, silver));
  });

  // One bar per week. Empty weeks keep a tick so gaps read as zero, not as missing data.
  const weeks = toWeeks(days);
  const max = Math.max(1, ...weeks.map((week) => week.count));
  const step = (inner - plotHeight * slant) / weeks.length;
  const barWidth = step - 6;
  const peak = weeks.findIndex((week) => week.count === max);
  let previousMonth = weeks[0].start.slice(5, 7);
  weeks.forEach((week, i) => {
    const x = PAD + i * step;
    if (week.count > 0) {
      const h = Math.max(6, (week.count / max) * plotHeight);
      parts.push(slab(x, baseline - h, barWidth, h, i === peak ? red : orange));
    } else {
      parts.push(slab(x, baseline - 3, barWidth, 3, steel));
    }
    const month = week.start.slice(5, 7);
    if (month !== previousMonth) {
      parts.push(draw(months[Number(month) - 1], x, baseline + 34, 20, silver));
      previousMonth = month;
    }
  });
  if (peak >= 0) {
    const label = `${max} in one week`;
    const half = measure(label, 20) / 2;
    const center = PAD + peak * step + barWidth / 2 + plotHeight * slant;
    const x = Math.min(W - PAD - half, Math.max(PAD + half, center));
    parts.push(draw(label, x, baseline - plotHeight - 14, 20, white, "r", "middle"));
  }

  // Languages: one bar that always adds up to 100%.
  parts.push(draw("Source code by language, notebooks not counted", PAD, 488, 20, silver));
  const barHeight = 28;
  const usable = inner - barHeight * slant;
  let x = PAD;
  let labelX = PAD;
  languages.forEach(({ label, pct }, i) => {
    const width = (usable * pct) / 100;
    parts.push(slab(x, 510, Math.max(2, width - 5), barHeight, ramp[i]));
    x += width;
    const text = `${label} ${pct.toFixed(0)}%`;
    parts.push(slab(labelX, 571, 16, 16, ramp[i]));
    parts.push(draw(text, labelX + 28, 586, 20, white));
    labelX += 28 + measure(text, 20) + 30;
  });

  const summary =
    `${total} contributions in the last 365 days on ${activeDays} active days, ` +
    `longest streak ${longestStreak} days. Languages: ` +
    languages.map(({ label, pct }) => `${label} ${pct.toFixed(0)}%`).join(", ") + ".";

  return (
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-labelledby="t d">` +
    `<title id="t">GitHub activity of ${username}</title><desc id="d">${escapeXml(summary)}</desc>` +
    `${renderDefs()}${parts.join("")}</svg>\n`
  );
}

function writeSvgSafe(filePath, svg) {
  if (!svg.trimStart().startsWith("<svg") && !svg.includes("<svg")) {
    throw new Error(`Refusing to write invalid SVG to ${filePath}`);
  }
  if (svg.length < 500) {
    throw new Error(`Refusing to write suspiciously small SVG to ${filePath} (${svg.length} bytes)`);
  }
  const tmp = `${filePath}.tmp`;
  fs.writeFileSync(tmp, svg);
  fs.renameSync(tmp, filePath);
}

async function githubGraphQL(query, variables = {}) {
  const response = await fetch("https://api.github.com/graphql", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ query, variables }),
  });

  const result = await response.json();

  if (!response.ok || result.errors?.length) {
    throw new Error(JSON.stringify(result.errors ?? result, null, 2));
  }

  return result.data;
}

async function main() {
  if (!token) {
    throw new Error("GITHUB_TOKEN is missing.");
  }

  const today = getLocalDate();
  const fromDate = shiftDate(today, -364);

  // Contribution calendar for the last 365 days.
  const contributionQuery = `
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar {
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
  `;

  const contributionData = await githubGraphQL(contributionQuery, {
    login: username,
    from: `${fromDate}T00:00:00+07:00`,
    to: `${today}T23:59:59+07:00`,
  });

  const calendar =
    contributionData.user.contributionsCollection.contributionCalendar;

  const recentDays = calendar.weeks
    .flatMap((week) => week.contributionDays)
    .filter((day) => day.date >= fromDate && day.date <= today)
    .sort((a, b) => a.date.localeCompare(b.date));

  if (recentDays.length === 0) {
    throw new Error("GitHub returned no contribution calendar days.");
  }

  const total = recentDays.reduce(
    (sum, day) => sum + day.contributionCount,
    0
  );

  const activeDays = recentDays.filter((day) => day.contributionCount > 0).length;

  let longestStreak = 0;
  let runningStreak = 0;

  for (const day of recentDays) {
    if (day.contributionCount > 0) {
      runningStreak++;
      longestStreak = Math.max(longestStreak, runningStreak);
    } else {
      runningStreak = 0;
    }
  }

  // Aggregate languages from up to 100 public, non-fork repositories.
  const languageQuery = `
    query($login: String!) {
      user(login: $login) {
        repositories(
          first: 100
          privacy: PUBLIC
          isFork: false
          ownerAffiliations: OWNER
          orderBy: { field: UPDATED_AT, direction: DESC }
        ) {
          nodes {
            name
            languages(first: 10, orderBy: { field: SIZE, direction: DESC }) {
              edges {
                size
                node {
                  name
                }
              }
            }
          }
        }
      }
    }
  `;

  const languageData = await githubGraphQL(languageQuery, {
    login: username,
  });

  const repositories = languageData.user.repositories.nodes.filter(
    (repo) => !vendoredRepositories.has(repo.name)
  );
  const languageTotals = new Map();
  let totalBytes = 0;

  for (const repo of repositories) {
    for (const edge of repo.languages.edges) {
      const name = edge.node.name;
      if (ignoredLanguages.has(name)) continue;
      languageTotals.set(name, (languageTotals.get(name) ?? 0) + edge.size);
      totalBytes += edge.size;
    }
  }

  const ranked = [...languageTotals]
    .map(([label, bytes]) => ({ label, pct: (bytes / totalBytes) * 100 }))
    .sort((a, b) => b.pct - a.pct);
  const languages = ranked.slice(0, 5).filter(({ pct }) => pct >= 1);
  const rest = 100 - languages.reduce((sum, { pct }) => sum + pct, 0);
  if (languages.length > 0 && rest >= 0.5) {
    languages.push({ label: "Other", pct: rest });
  }

  const activity = { days: recentDays, total, activeDays, longestStreak, languages };

  fs.mkdirSync("profile", { recursive: true });
  writeSvgSafe(path.join("profile", "activity.svg"), renderActivity(activity));

  console.log(`Updated statistics for ${username}`);
  console.log(`Contributions in last 365 days: ${total}`);
  console.log(`Active days: ${activeDays}`);
  console.log(`Longest streak in last 365 days: ${longestStreak} days`);
  console.log(`Repositories analyzed: ${repositories.length}`);
  console.log("Languages:", languages.map(({ label, pct }) => `${label} ${pct.toFixed(1)}%`).join(", "));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  main().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
