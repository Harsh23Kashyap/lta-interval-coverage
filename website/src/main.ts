import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Case {
  id: string; seed: number; u: number; edf: boolean; task: number; period: number;
  gt_viol: number; viol: number; viol_se_bm: number; viol_se_binom: number; viol_lag1: number; n_hyper: number;
  covered_bm: boolean; covered_binom: boolean;
}
interface Coverage { bm: { covered: number; of: number; rate: number }; binom: { covered: number; of: number; rate: number }; bm_ci: number[]; binom_ci: number[]; target: number[] }
type Filter = "all" | "discordant" | "both-missed";

const PREFS = "study-113-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const pct = (x: number) => (x * 100).toFixed(3) + "%";
const policy = (c: Case) => (c.edf ? "EDF" : "static priority");
const caseLabel = (c: Case) => `Seed ${c.seed}, ${policy(c)}, task ${c.task} (period ${c.period}), load ${c.u.toFixed(2)}`;

function interval(c: Case, se: number, z: number): [number, number] {
  return [Math.max(0, c.viol - z * se), c.viol + z * se];
}

function claimText(data: StudyData, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return esc(c.text);
}

function verdict(c: Case): string {
  if (c.covered_bm && c.covered_binom) return "Both intervals contain the exact rate.";
  if (c.covered_bm) return "Only the batch-means interval contains the exact rate; the binomial interval is too narrow.";
  if (c.covered_binom) return "Only the binomial interval contains the exact rate.";
  return "Neither interval contains the exact rate.";
}

function coverageChart(cov: Coverage, data: StudyData): string {
  const W = 640, x0 = 150, x1 = 610, lo = 0.6, hi = 1.0;
  const sx = (v: number) => x0 + ((v - lo) / (hi - lo)) * (x1 - x0);
  const rows = [
    { name: "Batch means", rate: cov.bm.rate, ci: cov.bm_ci, cls: "var(--accent)", y: 40 },
    { name: "Binomial", rate: cov.binom.rate, ci: cov.binom_ci, cls: "var(--binom)", y: 100 },
  ];
  const ticks = [0.6, 0.7, 0.8, 0.9, 1.0];
  const t = cov.target;
  const label = `Coverage of the exact (3,4) violation rate over ${cov.bm.of} tasks. ${claimText(data, "C1")} ${claimText(data, "C2")}`;
  return `<svg class="strip" viewBox="0 0 ${W} 160" role="img" aria-label="${label}">
    <rect x="${sx(t[0])}" y="16" width="${sx(t[1]) - sx(t[0])}" height="112" fill="var(--band)" stroke="var(--line)"/>
    <text x="${sx(t[1])}" y="12" font-size="12" text-anchor="end" fill="var(--muted)" font-family="var(--mono)">target ${t[0]} to ${t[1]}</text>
    ${ticks.map((v) => `<line x1="${sx(v)}" x2="${sx(v)}" y1="128" y2="134" stroke="var(--muted)"/><text x="${sx(v)}" y="150" font-size="12" text-anchor="middle" fill="var(--muted)" font-family="var(--mono)">${v.toFixed(1)}</text>`).join("")}
    <line x1="${x0}" x2="${x1}" y1="128" y2="128" stroke="var(--line)"/>
    ${rows.map((r) => `
      <text x="0" y="${r.y + 5}" font-size="14" fill="var(--text)">${r.name}</text>
      <line x1="${sx(r.ci[0])}" x2="${sx(r.ci[1])}" y1="${r.y}" y2="${r.y}" stroke="${r.cls}" stroke-width="2"/>
      <line x1="${sx(r.ci[0])}" x2="${sx(r.ci[0])}" y1="${r.y - 8}" y2="${r.y + 8}" stroke="${r.cls}" stroke-width="2"/>
      <line x1="${sx(r.ci[1])}" x2="${sx(r.ci[1])}" y1="${r.y - 8}" y2="${r.y + 8}" stroke="${r.cls}" stroke-width="2"/>
      <circle cx="${sx(r.rate)}" cy="${r.y}" r="6" fill="${r.cls}"/>
      <text x="${sx(r.rate)}" y="${r.y + 24}" font-size="12" text-anchor="middle" fill="var(--text)" font-family="var(--mono)">${r.rate.toFixed(3)}</text>`).join("")}
  </svg>`;
}

function caseStrip(c: Case, z: number): string {
  const bm = interval(c, c.viol_se_bm, z), bi = interval(c, c.viol_se_binom, z);
  const lo = Math.min(bm[0], bi[0], c.gt_viol), hi = Math.max(bm[1], bi[1], c.gt_viol);
  const pad = (hi - lo) * 0.15 || 1e-4;
  const a = Math.max(0, lo - pad), b = hi + pad;
  const W = 640, x0 = 20, x1 = 620;
  const sx = (v: number) => x0 + ((v - a) / (b - a)) * (x1 - x0);
  const bar = (iv: [number, number], y: number, col: string) =>
    `<line x1="${sx(iv[0])}" x2="${sx(iv[1])}" y1="${y}" y2="${y}" stroke="${col}" stroke-width="6" stroke-linecap="butt"/>
     <circle cx="${sx(c.viol)}" cy="${y}" r="5" fill="var(--raised)" stroke="${col}" stroke-width="2"/>`;
  const label = `Exact rate ${pct(c.gt_viol)}, estimate ${pct(c.viol)}, batch-means interval ${pct(bm[0])} to ${pct(bm[1])}, binomial interval ${pct(bi[0])} to ${pct(bi[1])}. ${verdict(c)}`;
  return `<svg class="strip" viewBox="0 0 ${W} 112" role="img" aria-label="${esc(label)}">
    ${bar(bm, 36, "var(--accent)")}
    ${bar(bi, 76, "var(--binom)")}
    <line x1="${sx(c.gt_viol)}" x2="${sx(c.gt_viol)}" y1="12" y2="100" stroke="var(--text)" stroke-width="2"/>
  </svg>`;
}

function evidence(c: Case, z: number): string {
  const bm = interval(c, c.viol_se_bm, z), bi = interval(c, c.viol_se_binom, z);
  return `<dl class="pair-list">
    <dt>Exact violation rate</dt><dd>${pct(c.gt_viol)}</dd>
    <dt>Sampler estimate</dt><dd>${pct(c.viol)}</dd>
    <dt>Batch-means interval</dt><dd>${pct(bm[0])} to ${pct(bm[1])}</dd>
    <dt>Binomial interval</dt><dd>${pct(bi[0])} to ${pct(bi[1])}</dd>
    <dt>Lag-1 autocorrelation of window indicators</dt><dd>${c.viol_lag1.toFixed(3)}</dd>
    <dt>Hyperperiods sampled per chain</dt><dd>${c.n_hyper}</dd>
  </dl>`;
}

function render(data: StudyData): void {
  const cases = (data.cases as Case[]) ?? [];
  const cov = data.coverage as Coverage;
  const z = data.z as number;
  if (!cases.length || !cov || typeof z !== "number") throw new Error("unexpected data shape");
  const discordant = cases.filter((c) => c.covered_bm && !c.covered_binom);
  const example = discordant[0] ?? cases[0];
  const prefs = readPrefs<{ filter: Filter; caseId: string }>(PREFS, { filter: "discordant", caseId: example.id });
  const filters: Record<Filter, (c: Case) => boolean> = {
    all: () => true,
    discordant: (c) => c.covered_bm && !c.covered_binom,
    "both-missed": (c) => !c.covered_bm && !c.covered_binom,
  };
  let filter: Filter = prefs.filter in filters ? prefs.filter : "discordant";
  let current: Case = cases.find((c) => c.id === prefs.caseId) ?? example;

  app.innerHTML = `
  <div class="split">
    <div>
      <h1>Checking weakly-hard failure intervals</h1>
<details class="study-question"><summary>Read the full question</summary><p>When a sampler estimates how often a task breaks its (3,4) weakly-hard constraint, does its 95% interval contain the exact rate?</p></details>
      <p class="lede">Cai, Phan and Thiagarajan (RTNS 2024) estimate long-run deadline miss ratios and (3,4) violation rates by sampling the schedule, and show the estimates sit close to the exact values. ${esc("Table 2 of the paper reports means of 0.026 to 0.039 pp and 99th percentiles of 0.351 to 0.518 pp.")} The paper reports point accuracy only. We asked whether the error bars around those estimates hold.</p>
      <div class="result">
        <p class="label">Our extension, 5-task sets, uniform distribution: batch-means interval</p>
        <p>${claimText(data, "C1")}</p>
      </div>
      <div class="result control">
        <p class="label">Same cohort, control: binomial interval</p>
        <p>${claimText(data, "C2")}</p>
      </div>
    </div>
    <aside class="card" aria-labelledby="example-h">
      <h2 id="example-h"><span class="bracket on" aria-hidden="true"></span>Saved example from the cohort</h2>
      <p class="mono">${esc(caseLabel(example))}</p>
      ${evidence(example, z)}
      <p class="verdict">${verdict(example)}</p>
      <div class="actions"><a class="button primary" href="#inspector" id="open-example">Inspect this case</a></div>
    </aside>
  </div>

  <section aria-labelledby="paper-h">
    <h2 id="paper-h"><span class="bracket" aria-hidden="true"></span> The paper: what it set out to do and how</h2>
    <p>The paper asks how to get the long-run average deadline miss ratio and weakly-hard violation rate of each task in a periodic task set whose execution times are random, without solving the full Markov chain of schedule states. Its method runs the schedule forward in several independent chains, stops when the chains agree by the R-hat diagnostic, and reports each task's average. It checks accuracy against exact ground truth under EDF and static-priority scheduling.</p>
    <p>A (3,4) weakly-hard violation is a window of four consecutive jobs of one task in which fewer than three meet their deadline.</p>
    <h3>What we reproduced: development slice, 5-task sets</h3>
    <p>${claimText(data, "C10")}</p>
    <p>${claimText(data, "C11")}</p>
  </section>

  <section aria-labelledby="ext-h">
    <h2 id="ext-h"><span class="bracket" aria-hidden="true"></span> Our extension: interval coverage on 5-task sets, uniform distribution</h2>
    <p>The paper's sampler gives a point estimate. We attached two 95% intervals to every estimate and counted how often each contained the exact violation rate. The binomial interval treats every window as independent; the batch-means interval allows for overlapping windows sharing jobs.</p>
    <figure>
      <div class="scroll-region" role="region" aria-label="Coverage chart" tabindex="0">${coverageChart(cov, data)}</div>
      <figcaption>
        <ul class="legend"><li><span class="key band"></span>Registered target band</li><li><span class="key bm"></span>Batch means, dot is coverage, whisker is the cluster-bootstrap 95% interval</li><li><span class="key binom"></span>Binomial</li></ul>
      </figcaption>
    </figure>
    <p>${claimText(data, "C3")}</p>
    <p>${claimText(data, "C4")}</p>
    <p>${claimText(data, "C5")}</p>
    <h3>Deadline miss ratio, same cohort</h3>
    <p>${claimText(data, "C6")}</p>
    <h3>Accuracy of the estimates, same cohort</h3>
    <p>${claimText(data, "C7")}</p>
  </section>

  <section id="inspector" aria-labelledby="app-h" tabindex="-1">
    <h2 id="app-h"><span class="bracket on" aria-hidden="true"></span> Inspect a task: (3,4) violation rate, extension cohort</h2>
    <p>Pick a real task from the ${cov.bm.of} eligible tasks, compare the two intervals against the exact rate, and export the case. The bundled checker recomputes both coverage verdicts from the exported values.</p>
    <fieldset>
      <legend>Show tasks</legend>
      <div class="choices">
        <label><input type="radio" name="filter" value="discordant" data-filter="discordant"> Covered by batch means only</label>
        <label><input type="radio" name="filter" value="both-missed" data-filter="both-missed"> Missed by both</label>
        <label><input type="radio" name="filter" value="all" data-filter="all"> All eligible tasks</label>
      </div>
    </fieldset>
    <div class="field">
      <label for="case">Task</label>
      <select id="case"></select>
    </div>
    <div class="card">
      <h3 id="case-title" class="mono"></h3>
      <div id="case-strip"></div>
      <ul class="legend"><li><span class="key truth"></span>Exact rate</li><li><span class="key bm"></span>Batch-means interval</li><li><span class="key binom"></span>Binomial interval</li></ul>
      <div id="case-evidence"></div>
      <p id="case-verdict" class="verdict" aria-live="polite"></p>
      <div class="actions">
        <button id="export" type="button" class="primary">Export this case</button>
        <button id="play" type="button">Step through tasks covered by batch means only</button>
        <button id="pause" type="button" disabled>Pause</button>
        <button id="reset" type="button">Reset</button>
      </div>
      <p class="muted">Playback: <span id="playstate">paused</span></p>
      <div id="static-list" class="static-list" hidden></div>
    </div>
  </section>

  <section aria-labelledby="more-h">
    <h2 id="more-h">Methods, evidence and sources</h2>
    <details>
      <summary>Methods and limits</summary>
      <div>
        <p>Every number comes from a fresh implementation, not the authors' code. ${claimText(data, "C8")}</p>
        <p>A task is covered when the distance between estimate and exact rate is at most ${z} standard errors. Tasks whose exact violation rate is 0 or 1 are left out, which is why ${cov.bm.of} of the cohort's tasks are eligible.</p>
        <ul class="plain">
          <li>Scope: 5-task sets and the uniform distribution only; the paper also used larger sets.</li>
          <li>The half-width sits exactly at the protocol's inconclusive limit, so a slightly different cohort could have made the result inconclusive.</li>
          <li>The sampler draws whole hyperperiods, so it matches the paper's setting with Delta = 12 and not the others.</li>
        </ul>
      </div>
    </details>
    <details>
      <summary>Evidence</summary>
      <div>
        <p>${claimText(data, "C9")}</p>
        <p>The protocol and code were sealed before the extension ran; a separate validator that imports none of the producer code recomputed the primary result. Page data: version <span class="mono">${esc(data.package_version)}</span>, sha256 <span class="mono">${esc(data.data_sha256.slice(0, 16))}</span>.</p>
      </div>
    </details>
    <details>
      <summary>Sources and licenses</summary>
      <div>
        <p>Paper: Cai, Phan and Thiagarajan, "Analysis of Long-term Average Behaviors of Probabilistic Task Systems", RTNS 2024, open access at <a href="https://www.cis.upenn.edu/~linhphan/papers/cai-rtns24.pdf">cis.upenn.edu</a>.</p>
        <p>The authors' code has no license, so it was neither run nor copied; the mechanism was reimplemented. Design review used the Unslop signs list by Damir Sokolovsky, CC BY 4.0.</p>
      </div>
    </details>
  </section>`;

  const select = app.querySelector<HTMLSelectElement>("#case")!;
  const title = app.querySelector<HTMLElement>("#case-title")!;
  const strip = app.querySelector<HTMLElement>("#case-strip")!;
  const ev = app.querySelector<HTMLElement>("#case-evidence")!;
  const vd = app.querySelector<HTMLElement>("#case-verdict")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = app.querySelector<HTMLButtonElement>("#pause")!;
  const resetBtn = app.querySelector<HTMLButtonElement>("#reset")!;
  const playstate = app.querySelector<HTMLElement>("#playstate")!;
  const staticList = app.querySelector<HTMLElement>("#static-list")!;

  const save = () => writePrefs(PREFS, { filter, caseId: current.id });
  const show = (c: Case) => {
    current = c;
    select.value = c.id;
    title.textContent = caseLabel(c);
    strip.innerHTML = caseStrip(c, z);
    ev.innerHTML = evidence(c, z);
    vd.textContent = verdict(c);
    save();
  };
  const fill = () => {
    const list = cases.filter(filters[filter]);
    select.innerHTML = list.map((c) => `<option value="${c.id}">${esc(caseLabel(c))}</option>`).join("");
    show(list.find((c) => c.id === current.id) ?? list[0] ?? cases[0]);
  };
  app.querySelectorAll<HTMLInputElement>("input[name=filter]").forEach((r) => {
    r.checked = r.value === filter;
    r.addEventListener("change", () => { filter = r.value as Filter; fill(); });
  });
  select.addEventListener("change", () => { const c = cases.find((x) => x.id === select.value); if (c) show(c); });
  app.querySelector("#open-example")!.addEventListener("click", () => {
    filter = "discordant";
    app.querySelectorAll<HTMLInputElement>("input[name=filter]").forEach((r) => (r.checked = r.value === filter));
    current = example;
    fill();
  });
  fill();

  app.querySelector("#export")!.addEventListener("click", () => {
    const bm = interval(current, current.viol_se_bm, z), bi = interval(current, current.viol_se_binom, z);
    downloadJson(`case-${current.id}.json`, {
      kind: "violation-interval-case", z, case: current,
      intervals: { batch_means: bm, binomial: bi }, verdict: verdict(current),
    }, data, ["C1", "C2", "C3"]);
  });

  const playback = new Playback(discordant.length, 1400, (i) => {
    if (filter !== "discordant") {
      filter = "discordant";
      app.querySelectorAll<HTMLInputElement>("input[name=filter]").forEach((r) => (r.checked = r.value === filter));
      fill();
    }
    show(discordant[i]);
  }, (s) => {
    playstate.textContent = s;
    pauseBtn.disabled = s !== "playing";
    playBtn.disabled = s === "playing";
  });
  playBtn.addEventListener("click", () => playback.play());
  pauseBtn.addEventListener("click", () => playback.pause());
  resetBtn.addEventListener("click", () => playback.reset());

  const applyMotion = () => {
    playBtn.hidden = reducedMotion.matches;
    pauseBtn.hidden = reducedMotion.matches;
    staticList.hidden = !reducedMotion.matches;
    if (reducedMotion.matches) {
      staticList.innerHTML = `<p>Tasks covered by batch means only:</p><ul class="plain">${discordant.map((c) => `<li class="mono">${esc(caseLabel(c))}</li>`).join("")}</ul>`;
    }
  };
  reducedMotion.addEventListener("change", applyMotion);
  applyMotion();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  app.hidden = true;
  app.removeAttribute("data-ready");
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
