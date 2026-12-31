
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

const themes = {
  light: { ink: "#171B22", mid: "#5B5F67", line: "#C9C6BA", accent: "#E45745", ramp: ["#171B22", "#2864DC", "#E6B84A", "#43866B", "#E45745", "#C9C6BA"] },
  dark: { ink: "#F5F4EF", mid: "#A6A8A6", line: "#4A4F58", accent: "#EE6D5C", ramp: ["#F5F4EF", "#6A96F0", "#E6B84A", "#5FAA8C", "#EE6D5C", "#5B616B"] },
};

// Outlined Inter, produced by artwork/design.py. GitHub blocks web fonts in
// README images, so text is drawn as paths to match the rest of the artwork.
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

export function renderActivity({ days, total, activeDays, longestStreak, languages }, theme) {
  const { ink, mid, line, accent, ramp } = theme;
  const { draw, measure, renderDefs } = createTypesetter();
  const W = 1000;
  const H = 460;
  const baseline = 190;
  const plotHeight = 140;
  const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const parts = [];

  // One bar per week. Empty weeks keep a tick so gaps read as zero, not as missing data.
  const weeks = toWeeks(days);
  const max = Math.max(1, ...weeks.map((week) => week.count));
  const step = W / weeks.length;
  const barWidth = step - 5;
  const peak = weeks.findIndex((week) => week.count === max);
  let previousMonth = weeks[0].start.slice(5, 7);
  weeks.forEach((week, i) => {
    const x = i * step;
    const h = week.count > 0 ? Math.max(4, (week.count / max) * plotHeight) : 2;
    parts.push(
      `<rect x="${x.toFixed(1)}" y="${(baseline - h).toFixed(1)}" width="${barWidth.toFixed(1)}" height="${h.toFixed(1)}" fill="${week.count === 0 ? line : i === peak ? accent : ink}"/>`
    );
    const month = week.start.slice(5, 7);
    if (month !== previousMonth) {
      parts.push(draw(months[Number(month) - 1], x, baseline + 28, 17, mid));
      previousMonth = month;
    }
  });
  if (peak >= 0) {
    const label = `${max} in one week`;
    const half = measure(label, 17) / 2;
    const x = Math.min(W - half, Math.max(half, peak * step + barWidth / 2));
    parts.push(draw(label, x, baseline - plotHeight - 12, 17, mid, "r", "middle"));
  }

  const facts = [
    [total, `${plural(total, "contribution")} in a year`],
    [sumLast(90, days), "in the last 90 days"],
    [activeDays, `active ${plural(activeDays, "day")}`],
    [longestStreak, "longest streak, in days"],
  ];
  facts.forEach(([value, label], i) => {
    parts.push(draw(value.toLocaleString("en-US"), i * 250, 284, 38, ink, "b"));
    parts.push(draw(label, i * 250, 312, 18, mid));
  });

  // Languages: one bar that always adds up to 100%.
  parts.push(draw("Source code by language, notebooks not counted", 0, 368, 18, mid));
  let x = 0;
  let labelX = 0;
  languages.forEach(({ label, pct }, i) => {
    const width = (W * pct) / 100;
    parts.push(
      `<rect x="${x.toFixed(1)}" y="386" width="${Math.max(1, width - 3).toFixed(1)}" height="14" fill="${ramp[i]}"/>`
    );
    x += width;
    const text = `${label} ${pct.toFixed(0)}%`;
    parts.push(`<rect x="${labelX.toFixed(1)}" y="426" width="12" height="12" fill="${ramp[i]}"/>`);
    parts.push(draw(text, labelX + 20, 438, 17, mid));
    labelX += 20 + measure(text, 17) + 26;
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
  for (const [name, theme] of Object.entries(themes)) {
    writeSvgSafe(path.join("profile", `activity-${name}.svg`), renderActivity(activity, theme));
  }

  console.log(`Updated statistics for ${username}`);
  console.log(`Contributions in last 365 days: ${total}`);
  console.log(`Active days: ${activeDays}`);
  console.log(`Longest streak in last 365 days: ${longestStreak} days`);
  console.log(`Repositories analyzed: ${repositories.length}`);
  console.log("Languages:", languages.map(({ label, pct }) => `${label} ${pct.toFixed(1)}%`).join(", "));
}

export { themes };

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  main().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
