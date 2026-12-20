(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const o of document.querySelectorAll('link[rel="modulepreload"]'))i(o);new MutationObserver(o=>{for(const r of o)if(r.type==="childList")for(const d of r.addedNodes)d.tagName==="LINK"&&d.rel==="modulepreload"&&i(d)}).observe(document,{childList:!0,subtree:!0});function n(o){const r={};return o.integrity&&(r.integrity=o.integrity),o.referrerPolicy&&(r.referrerPolicy=o.referrerPolicy),o.crossOrigin==="use-credentials"?r.credentials="include":o.crossOrigin==="anonymous"?r.credentials="omit":r.credentials="same-origin",r}function i(o){if(o.ep)return;o.ep=!0;const r=n(o);fetch(o.href,r)}})();async function N(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const t=await e.json();if(t.schema!==1||!Array.isArray(t.claims))throw new Error("unexpected data shape");return t}function D(e,t){try{const n=localStorage.getItem(e);if(!n)return t;const i=JSON.parse(n);return typeof i=="object"&&i!==null?{...t,...i}:t}catch{return t}}function H(e,t){try{localStorage.setItem(e,JSON.stringify(t))}catch{}}const g=window.matchMedia("(prefers-reduced-motion: reduce)");class U{constructor(t,n,i,o){this.steps=t,this.intervalMs=n,this.onStep=i,this.onState=o,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(g.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(t){this.step=Math.max(0,Math.min(t,this.steps-1)),this.onStep(this.step)}stop(t){window.clearInterval(this.timer),this.timer=void 0,this.onState(t)}}function W(e,t,n,i){const o={schema:1,package_version:n.package_version,data_sha256:n.data_sha256,claim_ids:i,exported_at:new Date().toISOString(),...t},r=new Blob([JSON.stringify(o,null,1)],{type:"application/json"}),d=document.createElement("a");d.href=URL.createObjectURL(r),d.download=e,d.click(),URL.revokeObjectURL(d.href)}const A="study-113-prefs",$=document.querySelector("#status"),P=document.querySelector("#error"),c=document.querySelector("#app"),b=e=>e.replace(/[&<>"]/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[t]),v=e=>(e*100).toFixed(3)+"%",J=e=>e.edf?"EDF":"static priority",L=e=>`Seed ${e.seed}, ${J(e)}, task ${e.task} (period ${e.period}), load ${e.u.toFixed(2)}`;function w(e,t,n){return[Math.max(0,e.viol-n*t),e.viol+n*t]}function m(e,t){const n=e.claims.find(i=>i.id===t);if(!n)throw new Error(`claim ${t} missing`);return b(n.text)}function E(e){return e.covered_bm&&e.covered_binom?"Both intervals contain the exact rate.":e.covered_bm?"Only the batch-means interval contains the exact rate; the binomial interval is too narrow.":e.covered_binom?"Only the binomial interval contains the exact rate.":"Neither interval contains the exact rate."}function z(e,t){const l=s=>150+(s-.6)/.4*460,u=[{name:"Batch means",rate:e.bm.rate,ci:e.bm_ci,cls:"var(--accent)",y:40},{name:"Binomial",rate:e.binom.rate,ci:e.binom_ci,cls:"var(--binom)",y:100}],h=[.6,.7,.8,.9,1],p=e.target;return`<svg class="strip" viewBox="0 0 640 160" role="img" aria-label="${`Coverage of the exact (3,4) violation rate over ${e.bm.of} tasks. ${m(t,"C1")} ${m(t,"C2")}`}">
    <rect x="${l(p[0])}" y="16" width="${l(p[1])-l(p[0])}" height="112" fill="var(--band)" stroke="var(--line)"/>
    <text x="${l(p[1])}" y="12" font-size="12" text-anchor="end" fill="var(--muted)" font-family="var(--mono)">target ${p[0]} to ${p[1]}</text>
    ${h.map(s=>`<line x1="${l(s)}" x2="${l(s)}" y1="128" y2="134" stroke="var(--muted)"/><text x="${l(s)}" y="150" font-size="12" text-anchor="middle" fill="var(--muted)" font-family="var(--mono)">${s.toFixed(1)}</text>`).join("")}
    <line x1="150" x2="610" y1="128" y2="128" stroke="var(--line)"/>
    ${u.map(s=>`
      <text x="0" y="${s.y+5}" font-size="14" fill="var(--text)">${s.name}</text>
      <line x1="${l(s.ci[0])}" x2="${l(s.ci[1])}" y1="${s.y}" y2="${s.y}" stroke="${s.cls}" stroke-width="2"/>
      <line x1="${l(s.ci[0])}" x2="${l(s.ci[0])}" y1="${s.y-8}" y2="${s.y+8}" stroke="${s.cls}" stroke-width="2"/>
      <line x1="${l(s.ci[1])}" x2="${l(s.ci[1])}" y1="${s.y-8}" y2="${s.y+8}" stroke="${s.cls}" stroke-width="2"/>
      <circle cx="${l(s.rate)}" cy="${s.y}" r="6" fill="${s.cls}"/>
      <text x="${l(s.rate)}" y="${s.y+24}" font-size="12" text-anchor="middle" fill="var(--text)" font-family="var(--mono)">${s.rate.toFixed(3)}</text>`).join("")}
  </svg>`}function K(e,t){const n=w(e,e.viol_se_bm,t),i=w(e,e.viol_se_binom,t),o=Math.min(n[0],i[0],e.gt_viol),r=Math.max(n[1],i[1],e.gt_viol),d=(r-o)*.15||1e-4,l=Math.max(0,o-d),u=r+d,h=640,p=20,k=620,s=f=>p+(f-l)/(u-l)*(k-p),S=(f,x,_)=>`<line x1="${s(f[0])}" x2="${s(f[1])}" y1="${x}" y2="${x}" stroke="${_}" stroke-width="6" stroke-linecap="butt"/>
     <circle cx="${s(e.viol)}" cy="${x}" r="5" fill="var(--raised)" stroke="${_}" stroke-width="2"/>`,T=`Exact rate ${v(e.gt_viol)}, estimate ${v(e.viol)}, batch-means interval ${v(n[0])} to ${v(n[1])}, binomial interval ${v(i[0])} to ${v(i[1])}. ${E(e)}`;return`<svg class="strip" viewBox="0 0 ${h} 112" role="img" aria-label="${b(T)}">
    ${S(n,36,"var(--accent)")}
    ${S(i,76,"var(--binom)")}
    <line x1="${s(e.gt_viol)}" x2="${s(e.gt_viol)}" y1="12" y2="100" stroke="var(--text)" stroke-width="2"/>
  </svg>`}function O(e,t){const n=w(e,e.viol_se_bm,t),i=w(e,e.viol_se_binom,t);return`<dl class="pair-list">
    <dt>Exact violation rate</dt><dd>${v(e.gt_viol)}</dd>
    <dt>Sampler estimate</dt><dd>${v(e.viol)}</dd>
    <dt>Batch-means interval</dt><dd>${v(n[0])} to ${v(n[1])}</dd>
    <dt>Binomial interval</dt><dd>${v(i[0])} to ${v(i[1])}</dd>
    <dt>Lag-1 autocorrelation of window indicators</dt><dd>${e.viol_lag1.toFixed(3)}</dd>
    <dt>Hyperperiods sampled per chain</dt><dd>${e.n_hyper}</dd>
  </dl>`}function Y(e){const t=e.cases??[],n=e.coverage,i=e.z;if(!t.length||!n||typeof i!="number")throw new Error("unexpected data shape");const o=t.filter(a=>a.covered_bm&&!a.covered_binom),r=o[0]??t[0],d=D(A,{filter:"discordant",caseId:r.id}),l={all:()=>!0,discordant:a=>a.covered_bm&&!a.covered_binom,"both-missed":a=>!a.covered_bm&&!a.covered_binom};let u=d.filter in l?d.filter:"discordant",h=t.find(a=>a.id===d.caseId)??r;c.innerHTML=`
  <div class="split">
    <div>
      <h1>Checking weakly-hard failure intervals</h1>
<details class="study-question"><summary>Read the full question</summary><p>When a sampler estimates how often a task breaks its (3,4) weakly-hard constraint, does its 95% interval contain the exact rate?</p></details>
      <p class="lede">Cai, Phan and Thiagarajan (RTNS 2024) estimate long-run deadline miss ratios and (3,4) violation rates by sampling the schedule, and show the estimates sit close to the exact values. ${b("Table 2 of the paper reports means of 0.026 to 0.039 pp and 99th percentiles of 0.351 to 0.518 pp.")} The paper reports point accuracy only. We asked whether the error bars around those estimates hold.</p>
      <div class="result">
        <p class="label">Our extension, 5-task sets, uniform distribution: batch-means interval</p>
        <p>${m(e,"C1")}</p>
      </div>
      <div class="result control">
        <p class="label">Same cohort, control: binomial interval</p>
        <p>${m(e,"C2")}</p>
      </div>
    </div>
    <aside class="card" aria-labelledby="example-h">
      <h2 id="example-h"><span class="bracket on" aria-hidden="true"></span>Saved example from the cohort</h2>
      <p class="mono">${b(L(r))}</p>
      ${O(r,i)}
      <p class="verdict">${E(r)}</p>
      <div class="actions"><a class="button primary" href="#inspector" id="open-example">Inspect this case</a></div>
    </aside>
  </div>

  <section aria-labelledby="paper-h">
    <h2 id="paper-h"><span class="bracket" aria-hidden="true"></span> The paper: what it set out to do and how</h2>
    <p>The paper asks how to get the long-run average deadline miss ratio and weakly-hard violation rate of each task in a periodic task set whose execution times are random, without solving the full Markov chain of schedule states. Its method runs the schedule forward in several independent chains, stops when the chains agree by the R-hat diagnostic, and reports each task's average. It checks accuracy against exact ground truth under EDF and static-priority scheduling.</p>
    <p>A (3,4) weakly-hard violation is a window of four consecutive jobs of one task in which fewer than three meet their deadline.</p>
    <h3>What we reproduced: development slice, 5-task sets</h3>
    <p>${m(e,"C10")}</p>
    <p>${m(e,"C11")}</p>
  </section>

  <section aria-labelledby="ext-h">
    <h2 id="ext-h"><span class="bracket" aria-hidden="true"></span> Our extension: interval coverage on 5-task sets, uniform distribution</h2>
    <p>The paper's sampler gives a point estimate. We attached two 95% intervals to every estimate and counted how often each contained the exact violation rate. The binomial interval treats every window as independent; the batch-means interval allows for overlapping windows sharing jobs.</p>
    <figure>
      <div class="scroll-region" role="region" aria-label="Coverage chart" tabindex="0">${z(n,e)}</div>
      <figcaption>
        <ul class="legend"><li><span class="key band"></span>Registered target band</li><li><span class="key bm"></span>Batch means, dot is coverage, whisker is the cluster-bootstrap 95% interval</li><li><span class="key binom"></span>Binomial</li></ul>
      </figcaption>
    </figure>
    <p>${m(e,"C3")}</p>
    <p>${m(e,"C4")}</p>
    <p>${m(e,"C5")}</p>
    <h3>Deadline miss ratio, same cohort</h3>
    <p>${m(e,"C6")}</p>
    <h3>Accuracy of the estimates, same cohort</h3>
    <p>${m(e,"C7")}</p>
  </section>

  <section id="inspector" aria-labelledby="app-h" tabindex="-1">
    <h2 id="app-h"><span class="bracket on" aria-hidden="true"></span> Inspect a task: (3,4) violation rate, extension cohort</h2>
    <p>Pick a real task from the ${n.bm.of} eligible tasks, compare the two intervals against the exact rate, and export the case. The bundled checker recomputes both coverage verdicts from the exported values.</p>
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
        <p>Every number comes from a fresh implementation, not the authors' code. ${m(e,"C8")}</p>
        <p>A task is covered when the distance between estimate and exact rate is at most ${i} standard errors. Tasks whose exact violation rate is 0 or 1 are left out, which is why ${n.bm.of} of the cohort's tasks are eligible.</p>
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
        <p>${m(e,"C9")}</p>
        <p>The protocol and code were sealed before the extension ran; a separate validator that imports none of the producer code recomputed the primary result. Page data: version <span class="mono">${b(e.package_version)}</span>, sha256 <span class="mono">${b(e.data_sha256.slice(0,16))}</span>.</p>
      </div>
    </details>
    <details>
      <summary>Sources and licenses</summary>
      <div>
        <p>Paper: Cai, Phan and Thiagarajan, "Analysis of Long-term Average Behaviors of Probabilistic Task Systems", RTNS 2024, open access at <a href="https://www.cis.upenn.edu/~linhphan/papers/cai-rtns24.pdf">cis.upenn.edu</a>.</p>
        <p>The authors' code has no license, so it was neither run nor copied; the mechanism was reimplemented. Design review used the Unslop signs list by Damir Sokolovsky, CC BY 4.0.</p>
      </div>
    </details>
  </section>`;const p=c.querySelector("#case"),k=c.querySelector("#case-title"),s=c.querySelector("#case-strip"),S=c.querySelector("#case-evidence"),T=c.querySelector("#case-verdict"),f=c.querySelector("#play"),x=c.querySelector("#pause"),_=c.querySelector("#reset"),R=c.querySelector("#playstate"),j=c.querySelector("#static-list"),F=()=>H(A,{filter:u,caseId:h.id}),q=a=>{h=a,p.value=a.id,k.textContent=L(a),s.innerHTML=K(a,i),S.innerHTML=O(a,i),T.textContent=E(a),F()},C=()=>{const a=t.filter(l[u]);p.innerHTML=a.map(y=>`<option value="${y.id}">${b(L(y))}</option>`).join(""),q(a.find(y=>y.id===h.id)??a[0]??t[0])};c.querySelectorAll("input[name=filter]").forEach(a=>{a.checked=a.value===u,a.addEventListener("change",()=>{u=a.value,C()})}),p.addEventListener("change",()=>{const a=t.find(y=>y.id===p.value);a&&q(a)}),c.querySelector("#open-example").addEventListener("click",()=>{u="discordant",c.querySelectorAll("input[name=filter]").forEach(a=>a.checked=a.value===u),h=r,C()}),C(),c.querySelector("#export").addEventListener("click",()=>{const a=w(h,h.viol_se_bm,i),y=w(h,h.viol_se_binom,i);W(`case-${h.id}.json`,{kind:"violation-interval-case",z:i,case:h,intervals:{batch_means:a,binomial:y},verdict:E(h)},e,["C1","C2","C3"])});const M=new U(o.length,1400,a=>{u!=="discordant"&&(u="discordant",c.querySelectorAll("input[name=filter]").forEach(y=>y.checked=y.value===u),C()),q(o[a])},a=>{R.textContent=a,x.disabled=a!=="playing",f.disabled=a==="playing"});f.addEventListener("click",()=>M.play()),x.addEventListener("click",()=>M.pause()),_.addEventListener("click",()=>M.reset());const B=()=>{f.hidden=g.matches,x.hidden=g.matches,j.hidden=!g.matches,g.matches&&(j.innerHTML=`<p>Tasks covered by batch means only:</p><ul class="plain">${o.map(a=>`<li class="mono">${b(L(a))}</li>`).join("")}</ul>`)};g.addEventListener("change",B),B()}async function I(){$.setAttribute("aria-busy","true"),$.textContent="Loading saved results",P.hidden=!0,c.hidden=!0,c.removeAttribute("data-ready");try{const e=await N();Y(e),c.hidden=!1,c.setAttribute("data-ready",""),$.setAttribute("aria-busy","false"),$.textContent="Saved results loaded"}catch{$.setAttribute("aria-busy","false"),$.textContent="",P.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{I()});I();
