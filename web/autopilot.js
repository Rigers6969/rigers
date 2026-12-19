// Autopilot page: on/off, nightly time, channels, YouTube connect, log.
(function () {
  const $ = (id) => document.getElementById(id);
  const VOICES = [["en-GB-RyanNeural", "Ryan (British)"], ["en-GB-ThomasNeural", "Thomas (British)"],
                  ["en-US-GuyNeural", "Guy (American - What If Lab)"]];
  // a voice set elsewhere (a playbook, an older version) stays in the list, so saving never swaps it for Ryan
  const voicesFor = (cur) => (cur && !VOICES.some(([v]) => v === cur) ? VOICES.concat([[cur, cur]]) : VOICES);
  let st = null, poll = null, dirty = false;

  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  async function api(url, body) {
    const r = await fetch(url, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {});
    const d = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(d.error || "Request failed");
    return d;
  }
  const err = (m) => { $("ap-error").textContent = m || ""; $("ap-error").classList.toggle("hidden", !m); };
  const when = (iso) => iso ? new Date(iso).toLocaleString([], { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }) : "never";

  function chanRow(c, i) {
    const opt = (v, l, cur) => `<option value="${v}"${String(v) === String(cur) ? " selected" : ""}>${l}</option>`;
    return `<div class="ap-chan" data-i="${i}">
      <div class="ap-switch${c.enabled ? " on" : ""}" data-k="enabled"><i></i></div>
      <div>
        <div class="ap-name"><input data-k="name" value="${esc(c.name)}" style="background:transparent;border:none;color:inherit;font:inherit;width:100%"></div>
        <div class="ap-meta">Last video: ${when(c.last_made)} &middot; ${c.used || 0} topics used
          &middot; <span class="ap-pill ${c.connected ? "ok" : "no"}">${c.connected ? "YouTube connected" : "YouTube not connected"}</span></div>
        <div class="ap-row">
          <select data-k="per_week">${[1, 2, 3, 4, 5, 6, 7].map((n) => opt(n, n + " video" + (n > 1 ? "s" : "") + " / week", c.per_week)).join("")}</select>
          <select data-k="length">${opt("long", "Long video (16:9)", c.length)}${opt("short", "Short (9:16)", c.length)}</select>
          <select data-k="voice">${voicesFor(c.voice).map(([v, l]) => opt(v, l, c.voice)).join("")}</select>
          <select data-k="publish">${opt("review", "I review it first (safest)", c.publish)}${opt("schedule", "Goes public by itself", c.publish)}${opt("private", "Uploads as private", c.publish)}</select>
          <select data-k="publish_hour">${Array.from({ length: 24 }, (_, h) => opt(h, "at " + String(h).padStart(2, "0") + ":00", c.publish_hour)).join("")}</select>
        </div>
      </div>
      <div class="ap-btns">
        <button class="btn-ghost" data-connect>${c.connected ? "Reconnect" : "Connect YouTube"}</button>
        <button class="btn-ghost" data-make>Make one now</button>
        <button class="btn-ghost" data-remove title="Remove">Remove</button>
      </div></div>`;
  }

  function readChans() {
    return [...document.querySelectorAll(".ap-chan")].map((row) => {
      const v = (k) => row.querySelector(`[data-k="${k}"]`);
      return { name: v("name").value, enabled: v("enabled").classList.contains("on"), per_week: +v("per_week").value,
               length: v("length").value, voice: v("voice").value, publish: v("publish").value, publish_hour: +v("publish_hour").value };
    });
  }

  function render() {
    const s = st.settings;
    $("ap-switch").classList.toggle("on", s.enabled);
    $("ap-state").innerHTML = s.enabled
      ? `On<small>Next run tonight at ${esc(s.run_time)}${st.last_run_day ? " &middot; last run " + esc(st.last_run_day) : ""}</small>`
      : "Off<small>Nothing runs until you switch it on.</small>";
    if (document.activeElement !== $("ap-time")) $("ap-time").value = s.run_time;
    if (!dirty) {
      $("ap-chans").innerHTML = s.channels.map(chanRow).join("") || '<p class="hint">No channels - add one.</p>';
      $("ap-engine").value = s.engine; $("ap-model").value = s.model || ""; $("ap-host").value = s.ollama_host || "";
      $("ap-key").placeholder = s.has_anthropic_key ? "Anthropic key saved (type to change)" : "Anthropic API key";
      const c = st.claude_cost || {};
      $("ap-cost").innerHTML = c.requests || c.last_month_dollars
        ? `Claude this month: <b>$${(c.dollars || 0).toFixed(2)}</b> (${c.requests} requests)` +
          (c.last_month_dollars ? ` &middot; last month $${c.last_month_dollars.toFixed(2)}` : "") +
          ` &middot; <span class="hint">an estimate from list prices; the exact bill is on console.anthropic.com</span>`
        : "";
      wireChans();
    }
    renderProgress();
    const sel = $("mk-chan");
    if (document.activeElement !== sel) {
      const cur = sel.value;
      sel.innerHTML = s.channels.map((c) => `<option>${esc(c.name)}</option>`).join("");
      if (cur) sel.value = cur;
    }
    $("ap-run").disabled = st.running;
    $("ap-secret").textContent = st.client_secret ? "client_secret.json found - step 1 is done." : "client_secret.json not found yet - do step 1 before connecting channels.";
    $("ap-log").innerHTML = st.log.length ? st.log.map((l) => `<div><time>${when(l.time)}</time>
      <span><b>${esc(l.channel)}</b> &middot; <span class="${l.ok ? "" : "bad"}">${esc(l.msg)}</span>
      ${l.url ? ` &middot; <a href="${esc(l.url)}" target="_blank" rel="noopener">open</a>` : ""}</span></div>`).join("")
      : '<p class="hint">Nothing yet.</p>';
    if (st.running && !poll) poll = setInterval(load, 2500);
    if (!st.running && poll) { clearInterval(poll); poll = null; }
  }

  function wireChans() {
    document.querySelectorAll(".ap-chan").forEach((row) => {
      const name = () => row.querySelector('[data-k="name"]').value;
      row.querySelector('[data-k="enabled"]').onclick = (e) => { e.currentTarget.classList.toggle("on"); dirty = true; };
      row.querySelectorAll("select,input").forEach((el) => el.onchange = () => { dirty = true; });
      row.querySelector("[data-remove]").onclick = () => { row.remove(); dirty = true; };
      row.querySelector("[data-make]").onclick = async () => {
        try { await saveAll(); await api("/api/autopilot/run", { channel: name() }); load(); } catch (e) { err(e.message); }
      };
      row.querySelector("[data-connect]").onclick = async (e) => {
        const b = e.currentTarget; b.textContent = "Finish in the browser..."; b.disabled = true;
        try { await saveAll(); st = await api("/api/autopilot/connect", { channel: name() }); err(""); render(); }
        catch (ex) { err(ex.message); b.textContent = "Connect YouTube"; b.disabled = false; }
      };
    });
  }

  async function saveAll(extra) {
    const body = Object.assign({ channels: readChans(), run_time: $("ap-time").value, engine: $("ap-engine").value,
      model: $("ap-model").value, ollama_host: $("ap-host").value }, extra || {});
    if ($("ap-key").value) body.anthropic_key = $("ap-key").value;
    st = await api("/api/autopilot/settings", body);
    dirty = false; err(""); render(); loadSetup();
  }

  function renderProgress() {
    const j = st.job || {};
    $("pg").classList.toggle("hidden", !st.running);
    $("mk-go").disabled = st.running;
    if (!st.running) return;
    const total = j.steps.length, step = Math.min(j.step || 0, total - 1);
    const pct = Math.round((step + 0.5) / total * 100);
    $("pg-title").textContent = j.channel ? `${j.channel} - ${j.length === "short" ? "Short" : "Long video"}` : "Starting...";
    const mins = j.started ? Math.max(0, Math.round((Date.now() - new Date(j.started)) / 60000)) : 0;
    $("pg-sub").textContent = (j.topic ? j.topic + " · " : "") + `${mins} min so far`;
    $("pg-pct").textContent = pct + "%";
    $("pg-bar").style.width = pct + "%";
    $("pg-steps").innerHTML = j.steps.map((label, i) =>
      `<li class="${i < step ? "done" : i === step ? "now" : ""}"><i>${i < step ? "✓" : ""}</i>${esc(label)}</li>`).join("");
    $("pg-msg").textContent = j.message || "";
  }

  let vids = [], vfilter = "all";
  const VLABEL = { review: "Waiting for review", uploaded: "On YouTube", skipped: "Skipped", failed: "Failed", made: "Made" };
  async function loadVideos() {
    try { vids = (await api("/api/autopilot/videos")).videos; renderVideos(); } catch (e) { err(e.message); }
  }
  function renderVideos() {
    const tabs = [["all", "All"], ["review", "To review"], ["uploaded", "On YouTube"], ["short", "Shorts"], ["long", "Long"]];
    $("vg-filters").innerHTML = tabs.map(([k, l]) => `<button data-f="${k}" class="${k === vfilter ? "on" : ""}">${l}</button>`).join("");
    $("vg-filters").querySelectorAll("button").forEach((b) => b.onclick = () => { vfilter = b.dataset.f; renderVideos(); });
    const list = vids.filter((v) => vfilter === "all" || (vfilter === "short" ? v.short : vfilter === "long" ? !v.short : v.state === vfilter));
    $("vg-grid").innerHTML = list.length ? list.map((v) => `<div class="vg-card" data-slug="${esc(v.slug)}">
        <div class="vg-pic" style="${v.thumb ? `background-image:url('/api/autopilot/review/${esc(v.slug)}/thumb/1')` : ""}">
          ${v.has_video ? '<div class="play"></div>' : ""}
          <span class="vg-tag ${v.state}">${VLABEL[v.state] || v.state}</span>
          <span class="vg-len">${v.short ? "Short" : "Long"}</span>
        </div>
        <div class="vg-info"><b>${esc(v.title)}</b><span>${esc(v.channel || "")}${v.channel ? " · " : ""}${when(v.made)}</span></div>
      </div>`).join("") : '<p class="hint">No videos here yet.</p>';
    $("vg-grid").querySelectorAll(".vg-card").forEach((c) => c.onclick = () => openVideo(vids.find((v) => v.slug === c.dataset.slug)));
  }
  function openVideo(v) {
    if (!v || !v.has_video) return;
    $("vg-title").textContent = v.title;
    $("vg-player").src = `/api/autopilot/videos/${encodeURIComponent(v.slug)}/file`;
    $("vg-dl").href = `/api/autopilot/videos/${encodeURIComponent(v.slug)}/file?download=1`;
    $("vg-yt").classList.toggle("hidden", !v.url);
    if (v.url) $("vg-yt").href = v.url;
    const post = $("vg-post");
    post.classList.toggle("hidden", !!v.url || !v.channel);
    post.disabled = false; post.textContent = "Post to YouTube now";
    post.onclick = async () => {
      if (!confirm(`Post "${v.title}" to ${v.channel} now? It goes public straight away.`)) return;
      post.disabled = true; post.textContent = "Uploading... (keep this open)";
      try {
        const r = await api(`/api/autopilot/videos/${encodeURIComponent(v.slug)}/post`, {});
        post.classList.add("hidden");
        $("vg-yt").href = r.url; $("vg-yt").classList.remove("hidden");
        loadVideos();
      } catch (e) { post.disabled = false; post.textContent = "Post to YouTube now"; alert(e.message); }
    };
    $("vg-modal").classList.remove("hidden");
    $("vg-player").play().catch(() => {});
  }
  $("vg-close").onclick = () => { $("vg-player").pause(); $("vg-player").removeAttribute("src"); $("vg-modal").classList.add("hidden"); };

  async function loadMediaKeys(d) {
    try {
      d = d || await api("/api/autopilot/media-keys");
      const tick = (on) => on ? "✅ saved" : "❌ not set";
      $("mk-state").textContent = `Pexels ${tick(d.pexels)} · Pixabay ${tick(d.pixabay)}`;
    } catch (e) { $("mk-state").textContent = ""; }
  }
  $("mk-save").onclick = async () => {
    try {
      const d = await api("/api/autopilot/media-keys", { pexels: $("mk-pexels").value, pixabay: $("mk-pixabay").value });
      $("mk-pexels").value = ""; $("mk-pixabay").value = ""; err("");
      loadMediaKeys(d); loadSetup();
    } catch (e) { err(e.message); }
  };
  loadMediaKeys();

  // "Before the first video": what this PC still needs, in plain words (hidden once everything is there)
  async function loadSetup() {
    try {
      const d = await api("/api/setup-check");
      const todo = d.checks.filter((c) => !c.ok);
      const must = todo.filter((c) => c.need);
      $("ap-check").classList.toggle("hidden", !must.length);
      $("ap-check-title").textContent = must.length ? `Before the first video: ${must.length} thing${must.length > 1 ? "s" : ""} to fix` : "Ready";
      $("ap-check-list").innerHTML = todo.map((c) => `<li><span class="ap-pill ${c.need ? "no" : ""}">${c.need ? "needed" : "later"}</span>
        <b>${esc(c.name)}</b><div class="hint">${esc(c.fix)}</div></li>`).join("");
    } catch (e) { /* the check is a helper - the page works without it */ }
  }
  loadSetup();

  function originalityBox(o) {
    if (!o || o.compared === undefined) return "";
    if (o.ok) return `<div class="hint" style="margin-top:10px">Originality: OK (compared with the last ${o.compared} videos)</div>`;
    const why = [o.opening_clash ? `the opening is almost the same as: "${esc(o.opening_clash)}"` : "",
      o.title_clash ? `the title is almost the same as: "${esc(o.title_clash)}"` : "",
      o.phrase_overlap >= 0.18 ? `${Math.round(o.phrase_overlap * 100)}% of its phrases are also in "${esc(o.closest)}"` : ""].filter(Boolean);
    return `<div class="rv-hooks" style="border-color:#e0a030"><b>Looks like an earlier video</b> - ${why.join("; ")}.
      YouTube can treat look-alike videos as "inauthentic content". Change the opening or title before approving.
      ${o.repeated_phrases && o.repeated_phrases.length ? `<div class="hint">Phrases used in 3+ recent videos: ${o.repeated_phrases.map(esc).join(" / ")}</div>` : ""}</div>`;
  }

  function factsBox(r) {
    if (r.fact_error) return `<div class="hint" style="margin-top:10px">Fact list failed (${esc(r.fact_error)}) - check the numbers yourself.</div>`;
    if (!r.facts || !r.facts.length) return "";
    const col = { high: "#e05050", medium: "#e0a030", low: "#7a8699" };
    return `<details class="rv-hooks" open><summary>Facts to check (${r.facts.length}, most important first)</summary><ol>${r.facts.map((f) =>
      `<li><b style="color:${col[f.risk] || "#7a8699"}">${esc(f.risk.toUpperCase())}</b> ${esc(f.claim)}<div class="hint">check: ${esc(f.check)}</div></li>`).join("")}</ol></details>`;
  }

  // Upload it yourself in YouTube Studio (the way that always works), then paste the link back here:
  // the video leaves the list and the weekly learning can read its views.
  function selfUploadBox(r) {
    const base = `/api/autopilot/review/${esc(r.slug)}`;
    return `<details class="rv-hooks rv-self" open><summary><b>Upload it yourself</b> (YouTube Studio, 2 minutes)</summary>
      <ol style="margin:8px 0 0 18px;padding:0;display:grid;gap:6px">
        <li><a class="btn-ghost" href="${base}/video?download=1">Download the video</a>
            ${r.thumbs && r.thumbs.length ? `<a class="btn-ghost" data-thumb-dl href="${base}/thumb/${r.thumbs[0]}?download=1">Download the thumbnail you picked</a>` : ""}</li>
        <li>On studio.youtube.com: Create &rarr; Upload videos. Paste
            <button type="button" class="btn-ghost" data-copy="title">Copy title</button>
            <button type="button" class="btn-ghost" data-copy="description">Copy description</button>
            <button type="button" class="btn-ghost" data-copy="tags">Copy tags</button></li>
        <li class="hint">Made for kids: <b>No</b>. Altered or synthetic content: <b>Yes</b> is the safe choice (the voice is AI).
            Schedule it for the channel's posting hour.</li>
        ${r.end_screen ? `<li class="hint">End screen: in Studio's <b>Editor &rarr; End screen</b>, pick the template with 1 video + Subscribe
            (the last 12 seconds are kept free for it). Same for every long video: about 30 seconds.</li>` : ""}
        <li>Paste the video's link here: <input type="text" data-url placeholder="https://youtu.be/..." style="max-width:260px">
            <button type="button" class="btn-primary" data-uploaded disabled>I uploaded it</button></li>
      </ol></details>`;
  }

  async function copyText(text, btn) {
    try { await navigator.clipboard.writeText(text); }
    catch (e) {  // clipboard needs https or localhost - fall back to a selectable box
      const t = document.createElement("textarea"); t.value = text; document.body.appendChild(t); t.select();
      document.execCommand("copy"); t.remove();
    }
    const was = btn.textContent; btn.textContent = "Copied ✓"; setTimeout(() => { btn.textContent = was; }, 1500);
  }

  async function loadReview() {
    try {
      const d = await api("/api/autopilot/review");
      $("ap-review").innerHTML = d.review.length ? d.review.map((r) => `<div class="rv" data-slug="${esc(r.slug)}">
        <video controls preload="metadata" src="/api/autopilot/review/${esc(r.slug)}/video"></video>
        <div>
          <div class="ap-meta">${esc(r.channel)} &middot; made ${when(r.made)}</div>
          <input type="text" value="${esc(r.title)}" maxlength="100">
          ${r.thumbs && r.thumbs.length ? `<div class="hint" style="margin-top:10px">Pick the thumbnail:</div><div class="rv-thumbs">${r.thumbs.map((n, k) =>
            `<img data-thumb="${n}" class="${k === 0 ? "on" : ""}" src="/api/autopilot/review/${esc(r.slug)}/thumb/${n}?t=${Date.now()}" alt="Thumbnail ${n}">`).join("")}</div>` : ""}
          ${r.hooks.length ? `<div class="rv-hooks">Opening hooks the AI tried (gold = used):<ol>${r.hooks.map((h) =>
            `<li class="${h.text === r.chosen_hook ? "on" : ""}">${esc(h.text)} <span class="hint">(${h.score})</span></li>`).join("")}</ol></div>` : ""}
          ${originalityBox(r.originality)}
          ${factsBox(r)}
          <div class="rv-checks">
            <label><input type="checkbox"> I watched it all, it's good</label>
            <label><input type="checkbox"> The facts and numbers are right</label>
            <label><input type="checkbox"> The title and thumbnail are mine / checked</label>
          </div>
          ${selfUploadBox(r)}
          <div class="ap-row">${r.connected ? `<button class="btn-ghost" data-ok disabled title="Until Google approves your app (API audit), YouTube keeps app uploads private">Approve &amp; upload by the app</button>` : ""}
            <button class="btn-ghost" data-no>Skip it</button></div>
        </div></div>`).join("") : '<p class="hint">Nothing waiting.</p>';
      document.querySelectorAll(".rv").forEach((row) => {
        const slug = row.dataset.slug, ok = row.querySelector("[data-ok]");
        const boxes = [...row.querySelectorAll(".rv-checks input")];
        row.querySelectorAll("[data-thumb]").forEach((img) => img.onclick = () => {
          row.querySelectorAll("[data-thumb]").forEach((x) => x.classList.remove("on")); img.classList.add("on");
        });
        const url = row.querySelector("[data-url]"), done = row.querySelector("[data-uploaded]");
        const checked = () => boxes.every((x) => x.checked);
        const refresh = () => {
          if (ok) ok.disabled = !checked();
          done.disabled = !checked() || !url.value.trim();
          done.title = checked() ? "" : "Tick the 3 checks above first";
        };
        boxes.forEach((b) => b.onchange = refresh);
        url.oninput = refresh;
        refresh();
        row.querySelectorAll("[data-thumb]").forEach((img) => img.addEventListener("click", () => {
          const dl = row.querySelector("[data-thumb-dl]");
          if (dl) dl.href = `/api/autopilot/review/${slug}/thumb/${img.dataset.thumb}?download=1`;
        }));
        row.querySelectorAll("[data-copy]").forEach((b) => b.onclick = async () => {
          try {
            const t = await api(`/api/autopilot/review/${slug}/upload-text`);
            if (b.dataset.copy === "title") t.title = row.querySelector("input[type=text]").value || t.title;
            copyText(t[b.dataset.copy] || "", b);
          } catch (e) { err(e.message); }
        });
        done.onclick = async () => {
          done.disabled = true;
          try {
            await api(`/api/autopilot/review/${slug}`, { action: "uploaded", url: url.value, title: row.querySelector("input[type=text]").value });
            load(); loadReview(); loadVideos();
          } catch (e) { err(e.message); refresh(); }
        };
        if (ok) ok.onclick = async () => {
          ok.disabled = true; ok.textContent = "Uploading...";
          try { await api(`/api/autopilot/review/${slug}`, { title: row.querySelector("input[type=text]").value,
            thumb: +((row.querySelector("[data-thumb].on") || {}).dataset || {}).thumb || 1 }); load(); loadReview(); loadVideos(); }
          catch (e) { err(e.message); ok.textContent = "Approve & upload by the app"; ok.disabled = false; }
        };
        row.querySelector("[data-no]").onclick = async () => {
          if (!confirm("Skip this video? It won't be uploaded.")) return;
          try { await api(`/api/autopilot/review/${slug}`, { action: "reject" }); load(); loadReview(); loadVideos(); } catch (e) { err(e.message); }
        };
      });
    } catch (e) { err(e.message); }
  }

  async function load() {
    const wasRunning = st && st.running;
    try { st = await api("/api/autopilot"); render(); } catch (e) { err(e.message); }
    if (wasRunning && st && !st.running) { loadReview(); loadVideos(); }
  }

  $("ap-switch").onclick = () => saveAll({ enabled: !st.settings.enabled }).catch((e) => err(e.message));
  $("ap-time").onchange = () => saveAll().catch((e) => err(e.message));
  $("ap-save").onclick = () => saveAll().catch((e) => err(e.message));
  $("ap-run").onclick = async () => { try { await saveAll(); await api("/api/autopilot/run", {}); load(); } catch (e) { err(e.message); } };
  $("ap-add").onclick = () => {
    $("ap-chans").insertAdjacentHTML("beforeend", chanRow({ name: "New channel", enabled: false, per_week: 1, length: "long",
      voice: "en-GB-RyanNeural", publish: "review", publish_hour: 17 }, document.querySelectorAll(".ap-chan").length));
    dirty = true; wireChans();
  };
  ["ap-engine", "ap-model", "ap-host", "ap-key"].forEach((id) => $(id).onchange = () => saveAll().catch((e) => err(e.message)));
  document.querySelectorAll("#mk-len button").forEach((b) => b.onclick = () => {
    document.querySelectorAll("#mk-len button").forEach((x) => x.classList.remove("on")); b.classList.add("on");
  });
  $("mk-go").onclick = async () => {
    const length = document.querySelector("#mk-len button.on").dataset.len;
    try {
      await api("/api/autopilot/run", { channel: $("mk-chan").value, length, brief: $("mk-brief").value });
      $("mk-brief").value = "";
      load();
      $("pg").scrollIntoView({ behavior: "smooth", block: "center" });
    } catch (e) { err(e.message); }
  };
  load();
  loadReview();
  loadVideos();
  setInterval(() => { if (!poll) load(); }, 15000);  // notices runs started on another device or at night
})();
