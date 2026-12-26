#!/usr/bin/env python3
"""Builds standalone companion-ui/index.html with all 249 ISO 3166-1 countries inlined."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COUNTRIES_JSON = (ROOT / "companion-ui/countries.json").read_text(encoding="utf-8")
# Validate JSON
countries = json.loads(COUNTRIES_JSON)
assert len(countries) == 249, f"Expected 249 countries, got {len(countries)}"

HTML = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Country Restriction Bypasser — Morphe Patch</title>
<style>
  :root {
    --font: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, "Noto Sans", sans-serif;
    --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    --radius-lg: 24px;
    --radius-md: 16px;
    --radius-sm: 12px;
    --radius-pill: 999px;
    --transition: 220ms cubic-bezier(0.2, 0.8, 0.2, 1);
  }

  [data-theme="dark"] {
    --bg: #0c0e13;
    --bg-elev: rgba(24, 28, 38, 0.72);
    --surface: rgba(28, 33, 45, 0.62);
    --surface-solid: #171b24;
    --surface-hover: rgba(42, 49, 66, 0.7);
    --border: rgba(255, 255, 255, 0.09);
    --border-strong: rgba(255, 255, 255, 0.16);
    --text: #eef1f7;
    --text-muted: #98a2b3;
    --text-subtle: #6b7688;
    --accent: #7aa2ff;
    --accent-bg: rgba(122, 162, 255, 0.14);
    --accent-border: rgba(122, 162, 255, 0.45);
    --ok: #3dd598;
    --ok-bg: rgba(61, 213, 152, 0.12);
    --warn: #f6b756;
    --warn-bg: rgba(246, 183, 86, 0.12);
    --err: #ff7b82;
    --err-bg: rgba(255, 123, 130, 0.12);
    --shadow: 0 20px 50px rgba(0, 0, 0, 0.42);
    --glow: radial-gradient(900px 420px at 15% -5%, rgba(122, 162, 255, 0.09), transparent 60%),
            radial-gradient(700px 360px at 90% 5%, rgba(61, 213, 152, 0.05), transparent 65%);
  }

  [data-theme="light"] {
    --bg: #f4f6fa;
    --bg-elev: rgba(255, 255, 255, 0.8);
    --surface: rgba(255, 255, 255, 0.72);
    --surface-solid: #ffffff;
    --surface-hover: rgba(235, 240, 248, 0.9);
    --border: rgba(15, 23, 42, 0.09);
    --border-strong: rgba(15, 23, 42, 0.16);
    --text: #111827;
    --text-muted: #4b5563;
    --text-subtle: #6b7280;
    --accent: #2f5fe0;
    --accent-bg: rgba(47, 95, 224, 0.1);
    --accent-border: rgba(47, 95, 224, 0.4);
    --ok: #0d8a59;
    --ok-bg: rgba(13, 138, 89, 0.1);
    --warn: #b4690e;
    --warn-bg: rgba(180, 105, 14, 0.1);
    --err: #c92a37;
    --err-bg: rgba(201, 42, 55, 0.1);
    --shadow: 0 18px 42px rgba(15, 23, 42, 0.08);
    --glow: radial-gradient(900px 420px at 15% -5%, rgba(47, 95, 224, 0.07), transparent 60%);
  }

  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; }
  body {
    font-family: var(--font);
    background: var(--bg);
    background-image: var(--glow);
    background-attachment: fixed;
    color: var(--text);
    min-height: 100vh;
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
  }

  .app {
    max-width: 980px;
    margin: 0 auto;
    padding: 20px 18px 56px;
  }

  /* Header */
  .topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 18px;
  }
  .brand {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .brand-icon {
    width: 42px;
    height: 42px;
    border-radius: 14px;
    background: var(--accent-bg);
    border: 1px solid var(--accent-border);
    display: grid;
    place-items: center;
    color: var(--accent);
    flex-shrink: 0;
  }
  .brand h1 {
    font-size: 1.12rem;
    font-weight: 650;
    margin: 0;
    letter-spacing: -0.015em;
  }
  .brand p {
    font-size: 0.78rem;
    color: var(--text-muted);
    margin: 0;
  }
  .icon-btn {
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    width: 38px;
    height: 38px;
    border-radius: var(--radius-pill);
    display: grid;
    place-items: center;
    cursor: pointer;
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    transition: var(--transition);
  }
  .icon-btn:hover { background: var(--surface-hover); border-color: var(--border-strong); }

  /* Stepper */
  .stepper {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 8px;
    margin-bottom: 18px;
    padding: 8px;
    border-radius: var(--radius-lg);
    background: var(--surface);
    border: 1px solid var(--border);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
  }
  .step {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 7px;
    padding: 9px 10px;
    border-radius: var(--radius-md);
    font-size: 0.78rem;
    font-weight: 560;
    color: var(--text-subtle);
    cursor: pointer;
    transition: var(--transition);
    border: 1px solid transparent;
    background: transparent;
  }
  .step:hover:not(:disabled) { color: var(--text); background: var(--surface-hover); }
  .step.active {
    color: var(--accent);
    background: var(--accent-bg);
    border-color: var(--accent-border);
  }
  .step.done { color: var(--ok); }
  .step:disabled { cursor: not-allowed; opacity: 0.55; }
  .step-num {
    width: 20px;
    height: 20px;
    border-radius: 99px;
    display: grid;
    place-items: center;
    font-size: 0.7rem;
    background: var(--border);
    flex-shrink: 0;
  }
  .step.active .step-num { background: var(--accent); color: #0c0e13; }
  .step.done .step-num { background: var(--ok-bg); color: var(--ok); }

  /* Glass Card */
  .card {
    background: var(--bg-elev);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 22px;
    backdrop-filter: blur(22px);
    -webkit-backdrop-filter: blur(22px);
    box-shadow: var(--shadow);
    animation: fadeSlide 240ms ease;
  }
  @keyframes fadeSlide {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
  }
  .card-title {
    margin: 0 0 4px;
    font-size: 1.24rem;
    font-weight: 660;
    letter-spacing: -0.02em;
  }
  .card-sub {
    margin: 0 0 18px;
    color: var(--text-muted);
    font-size: 0.88rem;
  }

  /* Dropzone */
  .dropzone {
    border: 1.5px dashed var(--border-strong);
    border-radius: var(--radius-lg);
    padding: 36px 20px;
    text-align: center;
    background: var(--surface);
    cursor: pointer;
    transition: var(--transition);
  }
  .dropzone:hover, .dropzone.drag {
    border-color: var(--accent);
    background: var(--accent-bg);
  }
  .dropzone-icon {
    width: 54px;
    height: 54px;
    border-radius: 18px;
    margin: 0 auto 12px;
    background: var(--accent-bg);
    color: var(--accent);
    display: grid;
    place-items: center;
  }
  .dropzone h3 { margin: 0 0 4px; font-size: 1rem; font-weight: 620; }
  .dropzone p { margin: 0; font-size: 0.82rem; color: var(--text-muted); }

  .row-actions {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-top: 18px;
  }
  .btn-group { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }

  .btn {
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    padding: 10px 18px;
    border-radius: var(--radius-pill);
    font-size: 0.86rem;
    font-weight: 600;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    transition: var(--transition);
    font-family: inherit;
  }
  .btn:hover:not(:disabled) { background: var(--surface-hover); border-color: var(--border-strong); }
  .btn:disabled { opacity: 0.45; cursor: not-allowed; }
  .btn-primary {
    background: var(--accent);
    color: #0b101b;
    border-color: transparent;
  }
  [data-theme="light"] .btn-primary { color: #ffffff; }
  .btn-primary:hover:not(:disabled) { filter: brightness(1.06); background: var(--accent); }

  .apk-pill {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 12px 14px;
    border-radius: var(--radius-md);
    background: var(--surface);
    border: 1px solid var(--border);
    margin-top: 14px;
    font-size: 0.84rem;
  }
  .apk-pill strong { display: block; font-size: 0.9rem; }
  .apk-pill span { color: var(--text-muted); font-size: 0.78rem; }

  /* Progress */
  .progress-wrap {
    margin: 18px 0;
  }
  .progress-track {
    height: 8px;
    background: var(--surface);
    border-radius: 99px;
    overflow: hidden;
    border: 1px solid var(--border);
  }
  .progress-bar {
    height: 100%;
    width: 0%;
    background: var(--accent);
    border-radius: 99px;
    transition: width 260ms ease;
  }
  .stage-list {
    display: grid;
    gap: 8px;
    margin-top: 16px;
  }
  .stage-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 11px 14px;
    border-radius: var(--radius-sm);
    background: var(--surface);
    border: 1px solid var(--border);
    font-size: 0.84rem;
    color: var(--text-muted);
  }
  .stage-item.active { color: var(--text); border-color: var(--accent-border); background: var(--accent-bg); }
  .stage-item.done { color: var(--ok); border-color: rgba(61, 213, 152, 0.25); }

  /* Country Selector */
  .search-box {
    position: relative;
    margin-bottom: 14px;
  }
  .search-box input {
    width: 100%;
    padding: 12px 16px 12px 42px;
    border-radius: var(--radius-pill);
    border: 1px solid var(--border-strong);
    background: var(--surface);
    color: var(--text);
    font-size: 0.92rem;
    outline: none;
    transition: var(--transition);
    font-family: inherit;
  }
  .search-box input:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 3px var(--accent-bg);
  }
  .search-box svg {
    position: absolute;
    left: 15px;
    top: 50%;
    transform: translateY(-50%);
    color: var(--text-subtle);
    pointer-events: none;
  }

  .selected-banner {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 12px 16px;
    border-radius: var(--radius-md);
    background: var(--accent-bg);
    border: 1px solid var(--accent-border);
    margin-bottom: 14px;
  }
  .selected-main { display: flex; align-items: center; gap: 12px; }
  .selected-flag { font-size: 1.7rem; line-height: 1; }
  .selected-meta { font-size: 0.76rem; color: var(--text-muted); font-family: var(--mono); }

  .section-label {
    font-size: 0.72rem;
    font-weight: 680;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-subtle);
    margin: 14px 2px 8px;
  }
  .popular-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
    gap: 8px;
    margin-bottom: 12px;
  }
  .country-list {
    max-height: 360px;
    overflow-y: auto;
    display: grid;
    gap: 6px;
    padding-right: 4px;
  }
  .country-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 10px 12px;
    border-radius: var(--radius-sm);
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    cursor: pointer;
    text-align: left;
    transition: var(--transition);
    font-family: inherit;
    width: 100%;
  }
  .country-item:hover { background: var(--surface-hover); border-color: var(--border-strong); }
  .country-item.selected {
    background: var(--accent-bg);
    border-color: var(--accent-border);
  }
  .country-left {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }
  .country-flag { font-size: 1.25rem; line-height: 1; flex-shrink: 0; }
  .country-name {
    font-size: 0.87rem;
    font-weight: 560;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .country-code {
    font-size: 0.72rem;
    font-family: var(--mono);
    color: var(--text-muted);
    background: var(--border);
    padding: 2px 7px;
    border-radius: 99px;
    flex-shrink: 0;
  }
  .country-item.selected .country-code { background: var(--accent); color: #0b101b; }
  [data-theme="light"] .country-item.selected .country-code { color: #fff; }

  /* KPI Grid */
  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-bottom: 16px;
  }
  .kpi {
    padding: 14px;
    border-radius: var(--radius-md);
    background: var(--surface);
    border: 1px solid var(--border);
  }
  .kpi-val { font-size: 1.48rem; font-weight: 700; letter-spacing: -0.02em; }
  .kpi-lbl { font-size: 0.75rem; color: var(--text-muted); margin-top: 2px; }
  .kpi.ok .kpi-val { color: var(--ok); }
  .kpi.warn .kpi-val { color: var(--warn); }
  .kpi.err .kpi-val { color: var(--err); }

  /* Callout */
  .callout {
    padding: 12px 14px;
    border-radius: var(--radius-md);
    border: 1px solid var(--border);
    background: var(--surface);
    font-size: 0.82rem;
    margin-bottom: 14px;
  }
  .callout.warn {
    border-color: rgba(246, 183, 86, 0.35);
    background: var(--warn-bg);
    color: var(--text);
  }
  .callout.info {
    border-color: var(--accent-border);
    background: var(--accent-bg);
  }

  /* Filter tabs */
  .tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
  .tab {
    padding: 6px 12px;
    border-radius: var(--radius-pill);
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text-muted);
    font-size: 0.78rem;
    font-weight: 560;
    cursor: pointer;
    font-family: inherit;
  }
  .tab.active { color: var(--accent); border-color: var(--accent-border); background: var(--accent-bg); }

  /* Findings table */
  .findings-list {
    display: grid;
    gap: 8px;
    max-height: 310px;
    overflow-y: auto;
    padding-right: 4px;
  }
  .finding {
    padding: 11px 13px;
    border-radius: var(--radius-sm);
    background: var(--surface);
    border: 1px solid var(--border);
  }
  .finding-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 4px;
  }
  .finding-title { font-size: 0.84rem; font-weight: 620; }
  .badge {
    font-size: 0.68rem;
    font-weight: 650;
    padding: 2px 8px;
    border-radius: 99px;
    letter-spacing: 0.02em;
  }
  .badge-ok { background: var(--ok-bg); color: var(--ok); }
  .badge-warn { background: var(--warn-bg); color: var(--warn); }
  .badge-err { background: var(--err-bg); color: var(--err); }
  .finding-loc { font-family: var(--mono); font-size: 0.73rem; color: var(--text-muted); word-break: break-all; }
  .finding-action { font-size: 0.77rem; color: var(--text-subtle); margin-top: 3px; }

  /* Option toggles */
  .options-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 8px;
    margin-top: 12px;
  }
  .toggle-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 10px 12px;
    border-radius: var(--radius-sm);
    background: var(--surface);
    border: 1px solid var(--border);
    font-size: 0.8rem;
    cursor: pointer;
  }
  .toggle-row small { display: block; color: var(--text-subtle); font-size: 0.72rem; }
  .toggle-row input[type="checkbox"] { accent-color: var(--accent); width: 17px; height: 17px; flex-shrink: 0; }

  /* Code block */
  pre.code-box {
    margin: 10px 0 0;
    padding: 13px 14px;
    border-radius: var(--radius-md);
    background: rgba(10, 12, 18, 0.75);
    border: 1px solid var(--border);
    color: #e5e9f0;
    font-family: var(--mono);
    font-size: 0.75rem;
    overflow-x: auto;
    white-space: pre-wrap;
    word-break: break-word;
  }
  [data-theme="light"] pre.code-box {
    background: #181c24;
    color: #eef1f7;
  }

  .hidden { display: none !important; }

  .toast {
    position: fixed;
    bottom: 20px;
    left: 50%;
    transform: translateX(-50%) translateY(20px);
    background: var(--surface-solid);
    border: 1px solid var(--border-strong);
    color: var(--text);
    padding: 10px 18px;
    border-radius: var(--radius-pill);
    font-size: 0.83rem;
    font-weight: 560;
    box-shadow: var(--shadow);
    opacity: 0;
    pointer-events: none;
    transition: var(--transition);
    z-index: 99;
  }
  .toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }

  @media (max-width: 720px) {
    .stepper { grid-template-columns: repeat(5, 1fr); padding: 6px; }
    .step span.step-label { display: none; }
    .kpi-grid { grid-template-columns: repeat(2, 1fr); }
    .card { padding: 16px; }
  }
</style>
</head>
<body>
<div class="app">
  <header class="topbar">
    <div class="brand">
      <div class="brand-icon" aria-hidden="true">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="12" r="10"/>
          <path d="M2 12h20"/>
          <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
        </svg>
      </div>
      <div>
        <h1>Country Restriction Bypasser</h1>
        <p>Morphe Patch Analyzer &amp; ISO 3166-1 Configuration Studio</p>
      </div>
    </div>
    <button class="icon-btn" id="themeToggle" title="Toggle theme" aria-label="Toggle light or dark theme">
      <svg id="themeIcon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
      </svg>
    </button>
  </header>

  <nav class="stepper" id="stepper" aria-label="Patching workflow">
    <button class="step active" data-step="1"><span class="step-num">1</span><span class="step-label">APK</span></button>
    <button class="step" data-step="2" disabled><span class="step-num">2</span><span class="step-label">Analyse</span></button>
    <button class="step" data-step="3"><span class="step-num">3</span><span class="step-label">Country</span></button>
    <button class="step" data-step="4" disabled><span class="step-num">4</span><span class="step-label">Report</span></button>
    <button class="step" data-step="5" disabled><span class="step-num">5</span><span class="step-label">Results</span></button>
  </nav>

  <!-- Step 1: Select APK -->
  <section class="card" id="step1">
    <h2 class="card-title">Select Target APK</h2>
    <p class="card-sub">Inspect an Android APK locally in your browser. Files never leave your device — DEX string/method tables and manifest entries are scanned client-side.</p>

    <div class="dropzone" id="dropzone" role="button" tabindex="0" aria-label="Choose APK file">
      <input type="file" id="apkInput" accept=".apk,.zip" hidden>
      <div class="dropzone-icon">
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
          <polyline points="17 8 12 3 7 8"/>
          <line x1="12" y1="3" x2="12" y2="15"/>
        </svg>
      </div>
      <h3>Drop your APK here or tap to browse</h3>
      <p>Supports standard .apk packages (classes*.dex, AndroidManifest.xml, res/values)</p>
    </div>

    <div class="apk-pill hidden" id="apkSummary">
      <div>
        <strong id="apkName">—</strong>
        <span id="apkMeta">—</span>
      </div>
      <button class="btn" id="clearApkBtn" type="button">Change</button>
    </div>

    <div class="row-actions">
      <button class="btn" id="demoApkBtn" type="button">Load Sample Demo APK</button>
      <div class="btn-group">
        <button class="btn" id="skipToCountryBtn" type="button">Choose Country First</button>
        <button class="btn btn-primary" id="startAnalysisBtn" type="button" disabled>Analyse Application →</button>
      </div>
    </div>
  </section>

  <!-- Step 2: Analyse Progress -->
  <section class="card hidden" id="step2">
    <h2 class="card-title">Analysing Application…</h2>
    <p class="card-sub" id="analysisSubtitle">Scanning DEX bytecode structures, manifest entries, and regional API signals.</p>

    <div class="progress-wrap">
      <div class="progress-track"><div class="progress-bar" id="progressBar"></div></div>
    </div>

    <div class="stage-list" id="stageList">
      <div class="stage-item" data-stage="0"><span>1. Inspecting APK archive &amp; manifest structure</span><span class="stage-state">Pending</span></div>
      <div class="stage-item" data-stage="1"><span>2. Reading DEX string, type &amp; method tables</span><span class="stage-state">Pending</span></div>
      <div class="stage-item" data-stage="2"><span>3. Detecting Telephony, Locale, TimeZone, Currency &amp; SystemProperties</span><span class="stage-state">Pending</span></div>
      <div class="stage-item" data-stage="3"><span>4. Classifying heuristic eligibility &amp; server-side limitations</span><span class="stage-state">Pending</span></div>
    </div>
  </section>

  <!-- Step 3: Country Selection -->
  <section class="card hidden" id="step3">
    <h2 class="card-title">Please select your preferred country:</h2>
    <p class="card-sub">Complete ISO 3166-1 list (all 249 countries &amp; territories). Your selection is saved locally for future patching sessions.</p>

    <div class="selected-banner" id="selectedBanner">
      <div class="selected-main">
        <span class="selected-flag" id="selFlag">🇺🇸</span>
        <div>
          <strong id="selName">United States</strong>
          <div class="selected-meta" id="selMeta">US · USA · 840 · en-US · America/New_York · USD · MCC 310</div>
        </div>
      </div>
      <span class="badge badge-ok">Selected</span>
    </div>

    <div class="search-box">
      <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
      </svg>
      <input type="search" id="countrySearch" placeholder="Search by country name, ISO code (US, IN, VN), or numeric code…" autocomplete="off">
    </div>

    <div id="popularSection">
      <div class="section-label">Popular Countries</div>
      <div class="popular-grid" id="popularGrid"></div>
    </div>

    <div class="section-label" id="allCountriesLabel">All Countries (A–Z)</div>
    <div class="country-list" id="countryList"></div>

    <div class="row-actions">
      <button class="btn" id="backFromCountryBtn" type="button">← Back</button>
      <button class="btn btn-primary" id="continueFromCountryBtn" type="button">View Analysis Report →</button>
    </div>
  </section>

  <!-- Step 4: Analysis Report -->
  <section class="card hidden" id="step4">
    <h2 class="card-title">Analysis Report</h2>
    <p class="card-sub" id="reportSubtitle">Review detected restrictions and confirm your Morphe patch options before patching.</p>

    <div class="kpi-grid">
      <div class="kpi ok"><div class="kpi-val" id="kpiBypassable">0</div><div class="kpi-lbl">Client-side bypassable</div></div>
      <div class="kpi warn"><div class="kpi-val" id="kpiPartial">0</div><div class="kpi-lbl">Partial / heuristic</div></div>
      <div class="kpi err"><div class="kpi-val" id="kpiServer">0</div><div class="kpi-lbl">Server-side only</div></div>
      <div class="kpi"><div class="kpi-val" id="kpiDex">0</div><div class="kpi-lbl">DEX / files scanned</div></div>
    </div>

    <div class="callout warn hidden" id="serverLimitCallout">
      <strong>Server-Side Limitation Notice:</strong> One or more server-enforced restrictions (e.g. IP geolocation, Play Integrity, MediaDrm/Widevine, Play Billing country, or HTTP geo-block codes) were detected. Client-side APK patching <strong>cannot</strong> legitimately bypass restrictions enforced exclusively by a remote server.
    </div>

    <div class="tabs" id="findingTabs">
      <button class="tab active" data-filter="all">All</button>
      <button class="tab" data-filter="bypassable">Bypassable</button>
      <button class="tab" data-filter="partial">Partial</button>
      <button class="tab" data-filter="server">Server-Only</button>
    </div>

    <div class="findings-list" id="findingsList"></div>

    <div class="section-label" style="margin-top:18px;">Morphe Patch Options</div>
    <div class="options-grid" id="optionsGrid"></div>

    <div class="row-actions">
      <div class="btn-group">
        <button class="btn" id="changeCountryBtn" type="button">Change Country</button>
      </div>
      <button class="btn btn-primary" id="startPatchBtn" type="button">Start Patching →</button>
    </div>
  </section>

  <!-- Step 5: Patching Results & Export -->
  <section class="card hidden" id="step5">
    <h2 class="card-title">Patching Plan &amp; Results Ready</h2>
    <p class="card-sub" id="resultsSubtitle">Review the targeted modification summary and apply it with Morphe Manager or Morphe CLI to generate the signed patched APK.</p>

    <div class="callout info">
      <strong>Browser Export Note:</strong> Because APK bytecode rewriting and cryptographic signing require the Morphe Patcher engine and a signing keystore, this companion UI generates the exact verified <strong>Morphe patch config JSON</strong>, <strong>analysis report</strong>, and <strong>Morphe CLI command</strong> for <code>patches-1.0.0.mpp</code>.
    </div>

    <div class="kpi-grid">
      <div class="kpi ok"><div class="kpi-val" id="resPlanned">0</div><div class="kpi-lbl">Targeted checks selected</div></div>
      <div class="kpi warn"><div class="kpi-val" id="resPartial">0</div><div class="kpi-lbl">Heuristic / partial</div></div>
      <div class="kpi err"><div class="kpi-val" id="resServer">0</div><div class="kpi-lbl">Not bypassable client-side</div></div>
      <div class="kpi"><div class="kpi-val" id="resCountry">US</div><div class="kpi-lbl">Selected ISO country</div></div>
    </div>

    <div class="section-label">Morphe CLI Command</div>
    <pre class="code-box" id="cliCommandBox"></pre>

    <div class="section-label">Generated Morphe Patch Options JSON</div>
    <pre class="code-box" id="configJsonBox"></pre>

    <div class="row-actions">
      <button class="btn" id="backToReportBtn" type="button">← Back to Report</button>
      <div class="btn-group">
        <button class="btn" id="copyCliBtn" type="button">Copy CLI Command</button>
        <button class="btn" id="downloadReportBtn" type="button">Export Report JSON</button>
        <button class="btn btn-primary" id="downloadConfigBtn" type="button">Export Patch Config JSON</button>
      </div>
    </div>
  </section>
</div>

<div class="toast" id="toast" role="status"></div>

<script>
const COUNTRIES = __COUNTRIES_JSON__;
const STORAGE_COUNTRY_KEY = "morphe_crb_preferred_country";
const STORAGE_THEME_KEY = "morphe_crb_theme";

const PATCH_OPTIONS_META = [
  { key: "patchTelephony", label: "Telephony & SIM country", desc: "SIM/Network ISO & MCC operator", def: true },
  { key: "patchLocale", label: "Locale country", desc: "Locale.getCountry() / ISO3 / tag", def: true },
  { key: "patchTimezoneAndCurrency", label: "TimeZone & Currency", desc: "Align ID & ISO 4217 code", def: true },
  { key: "patchSystemProperties", label: "Region system properties", desc: "gsm.sim.operator.iso-country etc.", def: true },
  { key: "patchResources", label: "Manifest & resource configs", desc: "Explicit country XML entries", def: true },
  { key: "patchEligibilityChecks", label: "Eligibility helpers (experimental)", desc: "High-confidence boolean checks", def: false },
  { key: "onlyInRegionContext", label: "Strict region-context mode", desc: "Avoid side effects in formatting", def: true },
  { key: "includeLibraryClasses", label: "Include third-party SDKs", desc: "Scan analytics/SDK classes too", def: false },
  { key: "addReportMetadata", label: "Write manifest audit metadata", desc: "Summary counts in manifest", def: true },
  { key: "dryRunAnalysisOnly", label: "Dry-run analysis only", desc: "Report without patching", def: false },
];

const state = {
  step: 1,
  apkFile: null,
  apkName: null,
  apkSize: 0,
  isDemo: false,
  selectedCode: loadSavedCountry(),
  analysis: null,
  findingFilter: "all",
  options: Object.fromEntries(PATCH_OPTIONS_META.map(o => [o.key, o.def])),
};

const byAlpha2 = Object.fromEntries(COUNTRIES.map(c => [c.alpha2, c]));

function loadSavedCountry() {
  try {
    const saved = localStorage.getItem(STORAGE_COUNTRY_KEY);
    if (saved && COUNTRIES.some(c => c.alpha2 === saved)) return saved;
  } catch (_) {}
  return "US";
}

function saveCountry(code) {
  try { localStorage.setItem(STORAGE_COUNTRY_KEY, code); } catch (_) {}
}

function showToast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => el.classList.remove("show"), 2600);
}

// Theme
function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  try { localStorage.setItem(STORAGE_THEME_KEY, theme); } catch (_) {}
  const icon = document.getElementById("themeIcon");
  icon.innerHTML = theme === "light"
    ? '<circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/>'
    : '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>';
}
try {
  const t = localStorage.getItem(STORAGE_THEME_KEY);
  if (t === "light" || t === "dark") applyTheme(t);
} catch (_) {}
document.getElementById("themeToggle").addEventListener("click", () => {
  const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
  applyTheme(next);
});

// Navigation
function goToStep(num) {
  state.step = num;
  for (let i = 1; i <= 5; i++) {
    document.getElementById("step" + i).classList.toggle("hidden", i !== num);
  }
  document.querySelectorAll(".step").forEach(btn => {
    const s = Number(btn.dataset.step);
    btn.classList.toggle("active", s === num);
    btn.classList.toggle("done", (s === 1 && !!state.apkName) || (s === 4 && !!state.analysis && num === 5));
    if (s === 2) btn.disabled = !state.analysis && !state.apkFile && !state.isDemo;
    if (s === 4) btn.disabled = !state.analysis;
    if (s === 5) btn.disabled = !state.analysis;
  });
  if (num === 3) renderCountrySelector();
  if (num === 4) renderReport();
  if (num === 5) renderResults();
}

document.querySelectorAll(".step").forEach(btn => {
  btn.addEventListener("click", () => {
    if (!btn.disabled) goToStep(Number(btn.dataset.step));
  });
});

// APK Selection
const dropzone = document.getElementById("dropzone");
const apkInput = document.getElementById("apkInput");

function setApkFile(file) {
  if (!file) return;
  state.apkFile = file;
  state.isDemo = false;
  state.apkName = file.name;
  state.apkSize = file.size;
  state.analysis = null;
  document.getElementById("apkName").textContent = file.name;
  document.getElementById("apkMeta").textContent = `${(file.size / (1024 * 1024)).toFixed(2)} MB · Ready for local static scan`;
  document.getElementById("apkSummary").classList.remove("hidden");
  document.getElementById("startAnalysisBtn").disabled = false;
}

dropzone.addEventListener("click", () => apkInput.click());
dropzone.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") apkInput.click(); });
apkInput.addEventListener("change", e => setApkFile(e.target.files[0]));
["dragenter", "dragover"].forEach(ev => dropzone.addEventListener(ev, e => { e.preventDefault(); dropzone.classList.add("drag"); }));
["dragleave", "drop"].forEach(ev => dropzone.addEventListener(ev, e => { e.preventDefault(); dropzone.classList.remove("drag"); }));
dropzone.addEventListener("drop", e => setApkFile(e.dataTransfer.files[0]));

document.getElementById("clearApkBtn").addEventListener("click", () => {
  state.apkFile = null;
  state.apkName = null;
  state.isDemo = false;
  state.analysis = null;
  apkInput.value = "";
  document.getElementById("apkSummary").classList.add("hidden");
  document.getElementById("startAnalysisBtn").disabled = true;
});

document.getElementById("demoApkBtn").addEventListener("click", () => {
  state.apkFile = null;
  state.isDemo = true;
  state.apkName = "sample-streaming-app-v4.2.apk";
  state.apkSize = 38_420_000;
  document.getElementById("apkName").textContent = state.apkName + " (Demo)";
  document.getElementById("apkMeta").textContent = "36.64 MB · Synthetic demo dataset to preview full workflow";
  document.getElementById("apkSummary").classList.remove("hidden");
  document.getElementById("startAnalysisBtn").disabled = false;
  showToast("Loaded sample demo APK");
});

document.getElementById("skipToCountryBtn").addEventListener("click", () => goToStep(3));
document.getElementById("startAnalysisBtn").addEventListener("click", runAnalysis);
document.getElementById("backFromCountryBtn").addEventListener("click", () => goToStep(state.analysis ? 4 : 1));
document.getElementById("continueFromCountryBtn").addEventListener("click", () => {
  if (state.analysis) goToStep(4);
  else if (state.apkFile || state.isDemo) runAnalysis();
  else {
    showToast("Saved country preference. Select an APK to analyse.");
    goToStep(1);
  }
});
document.getElementById("changeCountryBtn").addEventListener("click", () => goToStep(3));
document.getElementById("startPatchBtn").addEventListener("click", () => goToStep(5));
document.getElementById("backToReportBtn").addEventListener("click", () => goToStep(4));

// Real ZIP & DEX inspector (pure JS, offline)
async function inflateRaw(bytes) {
  if (typeof DecompressionStream === "undefined") return null;
  try {
    const ds = new DecompressionStream("deflate-raw");
    const writer = ds.writable.getWriter();
    writer.write(bytes);
    writer.close();
    const out = await new Response(ds.readable).arrayBuffer();
    return new Uint8Array(out);
  } catch (_) {
    return null;
  }
}

function readZipEntries(buffer) {
  const view = new DataView(buffer);
  const bytes = new Uint8Array(buffer);
  let eocd = -1;
  for (let i = Math.max(0, bytes.length - 65557); i <= bytes.length - 22; i++) {
    if (view.getUint32(i, true) === 0x06054b50) eocd = i;
  }
  if (eocd === -1) throw new Error("Not a valid APK/ZIP archive (EOCD record not found).");
  const count = view.getUint16(eocd + 10, true);
  let offset = view.getUint32(eocd + 16, true);
  const decoder = new TextDecoder("utf-8", { fatal: false });
  const entries = [];
  for (let i = 0; i < count && offset + 46 <= bytes.length; i++) {
    if (view.getUint32(offset, true) !== 0x02014b50) break;
    const method = view.getUint16(offset + 10, true);
    const compSize = view.getUint32(offset + 20, true);
    const uncompSize = view.getUint32(offset + 24, true);
    const nameLen = view.getUint16(offset + 28, true);
    const extraLen = view.getUint16(offset + 30, true);
    const commentLen = view.getUint16(offset + 32, true);
    const localOff = view.getUint32(offset + 42, true);
    const name = decoder.decode(bytes.subarray(offset + 46, offset + 46 + nameLen));
    entries.push({ name, method, compSize, uncompSize, localOff });
    offset += 46 + nameLen + extraLen + commentLen;
  }
  return entries;
}

async function extractEntry(buffer, entry) {
  const view = new DataView(buffer);
  const bytes = new Uint8Array(buffer);
  if (entry.localOff + 30 > bytes.length) return null;
  if (view.getUint32(entry.localOff, true) !== 0x04034b50) return null;
  const nameLen = view.getUint16(entry.localOff + 26, true);
  const extraLen = view.getUint16(entry.localOff + 28, true);
  const start = entry.localOff + 30 + nameLen + extraLen;
  const slice = bytes.subarray(start, start + entry.compSize);
  if (entry.method === 0) return slice;
  if (entry.method === 8) return await inflateRaw(slice);
  return null;
}

function scanDexStringsAndMethods(dexBytes, dexName, findings, seen) {
  if (!dexBytes || dexBytes.length < 112) return 0;
  const view = new DataView(dexBytes.buffer, dexBytes.byteOffset, dexBytes.byteLength);
  // Check DEX magic "dex\n"
  if (dexBytes[0] !== 0x64 || dexBytes[1] !== 0x65 || dexBytes[2] !== 0x78 || dexBytes[3] !== 0x0a) return 0;
  const stringCount = view.getUint32(56, true);
  const stringIdsOff = view.getUint32(60, true);
  const methodCount = view.getUint32(88, true);
  const methodIdsOff = view.getUint32(92, true);
  const typeCount = view.getUint32(64, true);
  const typeIdsOff = view.getUint32(68, true);

  const decoder = new TextDecoder("utf-8", { fatal: false });
  const strings = new Array(Math.min(stringCount, 60000));

  function readString(idx) {
    if (idx < 0 || idx >= stringCount) return "";
    const pos = stringIdsOff + idx * 4;
    if (pos + 4 > dexBytes.length) return "";
    let dataOff = view.getUint32(pos, true);
    // Skip ULEB128 utf16_size
    while (dataOff < dexBytes.length && (dexBytes[dataOff] & 0x80)) dataOff++;
    dataOff++;
    let end = dataOff;
    while (end < dexBytes.length && dexBytes[end] !== 0 && end - dataOff < 240) end++;
    return decoder.decode(dexBytes.subarray(dataOff, end));
  }

  function addFinding(key, item) {
    if (seen.has(key)) return;
    seen.add(key);
    findings.push(item);
  }

  const SYS_PROP_KEYS = [
    "gsm.sim.operator.iso-country", "gsm.operator.iso-country",
    "ro.csc.countryiso_code", "ro.boot.wificountrycode",
    "persist.sys.country", "persist.sys.locale", "ro.miui.region"
  ];
  const IP_GEO = ["ipinfo.io", "ip-api.com", "ipapi.co", "api.ipify.org", "icanhazip.com", "ifconfig.me/ip", "maxmind", "geoip", "cdn-cgi/trace"];
  const SERVER_ERR = ["not_available_in_your_country", "country_not_supported", "geo_blocked", "restricted_region", "unavailable for legal reasons", "/main/page_not_available", "notavailableactivity"];
  const API_PARAMS = ["country_code", "x-country-code", "x-country", "x-client-info", "x-client-status", "cf-ipcountry", "storefront_country", "market_country"];

  const scanLimit = Math.min(stringCount, 45000);
  for (let i = 0; i < scanLimit; i++) {
    const s = readString(i);
    if (i < strings.length) strings[i] = s;
    const low = s.toLowerCase();
    for (const k of SYS_PROP_KEYS) {
      if (s === k) addFinding("SP|" + k, {
        category: "System Property Region",
        bypassability: "bypassable",
        optionKey: "patchSystemProperties",
        location: `${dexName} [string pool]`,
        detail: `SystemProperties key "${k}"`,
        action: "Replace returned value with selected country profile"
      });
    }
    for (const m of IP_GEO) {
      if (low.includes(m)) addFinding("IP|" + m, {
        category: "IP Geolocation Endpoint",
        bypassability: "server",
        location: `${dexName} [string pool]`,
        detail: `IP geo endpoint marker "${m}"`,
        action: "Cannot bypass client-side; enforced via remote IP lookup"
      });
    }
    for (const e of SERVER_ERR) {
      if (low.includes(e)) addFinding("ERR|" + e, {
        category: "Server Geo-Block Response",
        bypassability: "server",
        location: `${dexName} [string pool]`,
        detail: `Server block marker "${s.slice(0, 72)}"`,
        action: "Cannot bypass remote rejection solely by client patching"
      });
    }
    for (const p of API_PARAMS) {
      if (low.includes(p)) addFinding("API|" + p, {
        category: "Outbound API Region Param/Header",
        bypassability: "partial",
        location: `${dexName} [string pool]`,
        detail: `Region API parameter/header "${s.slice(0, 72)}"`,
        action: "Reported — servers often cross-check against client IP"
      });
    }
    if (/^(is|check|can).*(country|region|geo).*(allow|eligib|support|avail|block|restrict)/i.test(s)) {
      addFinding("ELIG|" + s, {
        category: "Client Eligibility Helper",
        bypassability: "partial",
        optionKey: "patchEligibilityChecks",
        location: `${dexName} [method name]`,
        detail: `Candidate eligibility helper "${s}()"`,
        action: "Experimental opt-in boolean override"
      });
    }
  }

  // Inspect method_ids for exact Android API targets
  const readType = (idx) => {
    if (idx < 0 || idx >= typeCount) return "";
    const off = typeIdsOff + idx * 4;
    if (off + 4 > dexBytes.length) return "";
    const sIdx = view.getUint32(off, true);
    return sIdx < strings.length ? strings[sIdx] : readString(sIdx);
  };

  const mLimit = Math.min(methodCount, 65000);
  for (let i = 0; i < mLimit; i++) {
    const off = methodIdsOff + i * 8;
    if (off + 8 > dexBytes.length) break;
    const classIdx = view.getUint16(off, true);
    const nameIdx = view.getUint32(off + 4, true);
    const cls = readType(classIdx);
    const name = nameIdx < strings.length ? strings[nameIdx] : readString(nameIdx);

    if (cls === "Landroid/telephony/TelephonyManager;" &&
        ["getSimCountryIso", "getNetworkCountryIso", "getSimOperator", "getNetworkOperator"].includes(name)) {
      addFinding("TM|" + name, {
        category: "Telephony / SIM Country",
        bypassability: "bypassable",
        optionKey: "patchTelephony",
        location: `${dexName} -> ${cls}->${name}()`,
        detail: `TelephonyManager.${name}() call reference`,
        action: "Insert register-safe const-string after move-result-object"
      });
    } else if (cls === "Landroid/telephony/SubscriptionInfo;" && name === "getCountryIso") {
      addFinding("SUB|" + name, {
        category: "SubscriptionInfo Country",
        bypassability: "bypassable",
        optionKey: "patchTelephony",
        location: `${dexName} -> ${cls}->${name}()`,
        detail: "SubscriptionInfo.getCountryIso()",
        action: "Replace returned ISO country code"
      });
    } else if (cls === "Landroid/location/Country;" && name === "getCountryIso") {
      addFinding("CD|" + name, {
        category: "Android CountryDetector",
        bypassability: "bypassable",
        optionKey: "patchTelephony",
        location: `${dexName} -> ${cls}->${name}()`,
        detail: "Country.getCountryIso()",
        action: "Replace returned ISO alpha-2 code"
      });
    } else if (cls === "Ljava/util/Locale;" && ["getCountry", "getISO3Country", "getLanguage", "toLanguageTag"].includes(name)) {
      addFinding("LOC|" + name, {
        category: "Locale / Language Tag",
        bypassability: "bypassable",
        optionKey: "patchLocale",
        location: `${dexName} -> ${cls}->${name}()`,
        detail: `Locale.${name}()`,
        action: "Spoof in region-check contexts (strict mode enabled by default)"
      });
    } else if ((cls === "Landroid/content/res/Configuration;" && name === "getLocales") ||
               (cls === "Landroid/os/LocaleList;" && name === "getDefault")) {
      addFinding("LOCLIST|" + cls + "|" + name, {
        category: "Locale / Language Tag",
        bypassability: "partial",
        location: `${dexName} -> ${cls}->${name}()`,
        detail: `${cls.split("/").pop().replace(";", "")}.${name}() (LocaleList object)`,
        action: "Reported only — downstream getCountry()/getLanguage() calls are targeted"
      });
    } else if (cls === "Ljava/util/TimeZone;" && name === "getID") {
      addFinding("TZ|" + name, {
        category: "TimeZone",
        bypassability: "bypassable",
        optionKey: "patchTimezoneAndCurrency",
        location: `${dexName} -> ${cls}->${name}()`,
        detail: "TimeZone.getID()",
        action: "Align with selected country's primary IANA timezone"
      });
    } else if (cls === "Ljava/util/Currency;" && name === "getCurrencyCode") {
      addFinding("CUR|" + name, {
        category: "Currency",
        bypassability: "bypassable",
        optionKey: "patchTimezoneAndCurrency",
        location: `${dexName} -> ${cls}->${name}()`,
        detail: "Currency.getCurrencyCode()",
        action: "Align with selected country's ISO 4217 currency"
      });
    } else if (cls.startsWith("Lcom/google/android/play/core/integrity/") || name === "requestIntegrityToken") {
      addFinding("PI|integrity", {
        category: "Play Integrity / Attestation",
        bypassability: "server",
        location: `${dexName} -> ${cls}->${name}()`,
        detail: "Play Integrity attestation reference",
        action: "Cannot bypass — server-verified cryptographic attestation"
      });
    } else if (cls === "Landroid/media/MediaDrm;") {
      addFinding("DRM|mediadrm", {
        category: "DRM / Widevine Geo-Check",
        bypassability: "server",
        location: `${dexName} -> ${cls}->${name}()`,
        detail: "MediaDrm / Widevine licensing reference",
        action: "Cannot bypass — license servers enforce region server-side"
      });
    } else if (name === "getBillingConfigAsync") {
      addFinding("BILL|billing", {
        category: "Play Billing Country",
        bypassability: "server",
        location: `${dexName} -> ${cls}->${name}()`,
        detail: "Google Play Billing country lookup",
        action: "Cannot bypass — tied to Play account country server-side"
      });
    }
  }
  return methodCount;
}

function buildDemoAnalysis() {
  return {
    dexFiles: 4,
    totalEntries: 1248,
    manifestPresent: true,
    findings: [
      { category: "Telephony / SIM Country", bypassability: "bypassable", optionKey: "patchTelephony", location: "classes.dex -> Landroid/telephony/TelephonyManager;->getSimCountryIso()", detail: "TelephonyManager.getSimCountryIso() call reference", action: "Insert register-safe const-string after move-result-object" },
      { category: "Telephony / SIM Country", bypassability: "bypassable", optionKey: "patchTelephony", location: "classes.dex -> Landroid/telephony/TelephonyManager;->getNetworkCountryIso()", detail: "TelephonyManager.getNetworkCountryIso() call reference", action: "Insert register-safe const-string after move-result-object" },
      { category: "SubscriptionInfo Country", bypassability: "bypassable", optionKey: "patchTelephony", location: "classes2.dex -> Landroid/telephony/SubscriptionInfo;->getCountryIso()", detail: "SubscriptionInfo.getCountryIso()", action: "Replace returned ISO country code" },
      { category: "System Property Region", bypassability: "bypassable", optionKey: "patchSystemProperties", location: "classes2.dex [string pool]", detail: 'SystemProperties key "gsm.sim.operator.iso-country"', action: "Replace returned value with selected country profile" },
      { category: "Locale / Language Tag", bypassability: "bypassable", optionKey: "patchLocale", location: "classes.dex -> Ljava/util/Locale;->getCountry()", detail: "Locale.getCountry()", action: "Spoof in region-check contexts (strict mode enabled by default)" },
      { category: "TimeZone", bypassability: "bypassable", optionKey: "patchTimezoneAndCurrency", location: "classes3.dex -> Ljava/util/TimeZone;->getID()", detail: "TimeZone.getID()", action: "Align with selected country's primary IANA timezone" },
      { category: "Currency", bypassability: "bypassable", optionKey: "patchTimezoneAndCurrency", location: "classes3.dex -> Ljava/util/Currency;->getCurrencyCode()", detail: "Currency.getCurrencyCode()", action: "Align with selected country's ISO 4217 currency" },
      { category: "Client Eligibility Helper", bypassability: "partial", optionKey: "patchEligibilityChecks", location: "classes2.dex [method name]", detail: 'Candidate eligibility helper "isCountrySupported()"', action: "Experimental opt-in boolean override" },
      { category: "Outbound API Region Param/Header", bypassability: "partial", location: "classes3.dex [string pool]", detail: 'Region API parameter/header "country_code"', action: "Reported — servers often cross-check against client IP" },
      { category: "IP Geolocation Endpoint", bypassability: "server", location: "classes3.dex [string pool]", detail: 'IP geo endpoint marker "ipinfo.io"', action: "Cannot bypass client-side; enforced via remote IP lookup" },
      { category: "DRM / Widevine Geo-Check", bypassability: "server", location: "classes4.dex -> Landroid/media/MediaDrm;->openSession()", detail: "MediaDrm / Widevine licensing reference", action: "Cannot bypass — license servers enforce region server-side" },
      { category: "Server Geo-Block Response", bypassability: "server", location: "classes4.dex [string pool]", detail: 'Server block marker "not_available_in_your_country"', action: "Cannot bypass remote rejection solely by client patching" },
    ],
  };
}

function setStage(idx, status, label) {
  const item = document.querySelector(`.stage-item[data-stage="${idx}"]`);
  if (!item) return;
  item.classList.remove("active", "done");
  if (status) item.classList.add(status);
  item.querySelector(".stage-state").textContent = label;
}

const wait = ms => new Promise(r => setTimeout(r, ms));

async function runAnalysis() {
  goToStep(2);
  const bar = document.getElementById("progressBar");
  bar.style.width = "10%";
  for (let i = 0; i < 4; i++) setStage(i, "", "Pending");

  try {
    setStage(0, "active", "Scanning…");
    await wait(220);

    let result;
    if (state.isDemo) {
      bar.style.width = "35%";
      setStage(0, "done", "4 DEX files");
      setStage(1, "active", "Reading…");
      await wait(280);
      bar.style.width = "65%";
      setStage(1, "done", "Complete");
      setStage(2, "active", "Matching…");
      await wait(280);
      bar.style.width = "88%";
      setStage(2, "done", "7 signals");
      setStage(3, "active", "Classifying…");
      await wait(260);
      result = buildDemoAnalysis();
    } else {
      const buffer = await state.apkFile.arrayBuffer();
      const entries = readZipEntries(buffer);
      const dexEntries = entries.filter(e => /^classes\d*\.dex$/i.test(e.name));
      const manifestPresent = entries.some(e => e.name === "AndroidManifest.xml");
      bar.style.width = "32%";
      setStage(0, "done", `${entries.length} entries`);
      setStage(1, "active", `0 / ${dexEntries.length} DEX`);

      const findings = [];
      const seen = new Set();
      let methodsScanned = 0;
      for (let i = 0; i < dexEntries.length; i++) {
        const dexBytes = await extractEntry(buffer, dexEntries[i]);
        if (dexBytes) {
          methodsScanned += scanDexStringsAndMethods(dexBytes, dexEntries[i].name, findings, seen);
        }
        setStage(1, "active", `${i + 1} / ${dexEntries.length} DEX`);
        bar.style.width = `${32 + Math.round(((i + 1) / Math.max(1, dexEntries.length)) * 38)}%`;
      }
      setStage(1, "done", `${methodsScanned.toLocaleString()} methods`);
      setStage(2, "active", "Matching…");
      await wait(160);
      bar.style.width = "86%";
      setStage(2, "done", `${findings.filter(f => f.bypassability === "bypassable").length} hits`);
      setStage(3, "active", "Classifying…");
      await wait(160);

      result = { dexFiles: dexEntries.length, totalEntries: entries.length, manifestPresent, findings };
    }

    setStage(3, "done", "Done");
    bar.style.width = "100%";
    state.analysis = result;
    await wait(260);
    goToStep(3);
  } catch (err) {
    showToast("Analysis failed: " + err.message);
    goToStep(1);
  }
}

// Country Selector
function renderCountrySelector() {
  const sel = byAlpha2[state.selectedCode] || byAlpha2["US"];
  document.getElementById("selFlag").textContent = sel.flag;
  document.getElementById("selName").textContent = sel.name;
  document.getElementById("selMeta").textContent =
    `${sel.alpha2} · ${sel.alpha3} · ${sel.numeric} · ${sel.locale} · ${sel.timezone} · ${sel.currency} · MCC ${sel.mcc}`;

  const q = document.getElementById("countrySearch").value.trim().toLowerCase();
  const popSection = document.getElementById("popularSection");
  popSection.classList.toggle("hidden", q.length > 0);

  const popGrid = document.getElementById("popularGrid");
  popGrid.innerHTML = "";
  const popularOrder = ["US", "IN", "VN", "SG", "CN", "JP", "BD"];
  for (const code of popularOrder) {
    const c = byAlpha2[code];
    if (!c) continue;
    popGrid.appendChild(createCountryButton(c));
  }

  const filtered = COUNTRIES.filter(c => {
    if (!q) return true;
    return c.name.toLowerCase().includes(q) ||
           c.alpha2.toLowerCase().includes(q) ||
           c.alpha3.toLowerCase().includes(q) ||
           c.numeric.includes(q);
  });

  document.getElementById("allCountriesLabel").textContent = q
    ? `Matching Countries (${filtered.length})`
    : `All Countries (A–Z · ${COUNTRIES.length})`;

  const list = document.getElementById("countryList");
  list.innerHTML = "";
  const frag = document.createDocumentFragment();
  for (const c of filtered) frag.appendChild(createCountryButton(c));
  list.appendChild(frag);
}

function createCountryButton(c) {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "country-item" + (c.alpha2 === state.selectedCode ? " selected" : "");
  btn.innerHTML = `
    <span class="country-left">
      <span class="country-flag">${c.flag}</span>
      <span class="country-name">${c.name}</span>
    </span>
    <span class="country-code">${c.alpha2}</span>
  `;
  btn.addEventListener("click", () => {
    state.selectedCode = c.alpha2;
    saveCountry(c.alpha2);
    renderCountrySelector();
    showToast(`Selected ${c.flag} ${c.name} (${c.alpha2})`);
  });
  return btn;
}

document.getElementById("countrySearch").addEventListener("input", renderCountrySelector);

// Report
function renderReport() {
  const a = state.analysis;
  const c = byAlpha2[state.selectedCode];
  if (!a) return;

  const bypassable = a.findings.filter(f => f.bypassability === "bypassable").length;
  const partial = a.findings.filter(f => f.bypassability === "partial").length;
  const server = a.findings.filter(f => f.bypassability === "server").length;

  document.getElementById("reportSubtitle").textContent =
    `${state.apkName} · Preferred country: ${c.flag} ${c.name} (${c.alpha2})`;
  document.getElementById("kpiBypassable").textContent = bypassable;
  document.getElementById("kpiPartial").textContent = partial;
  document.getElementById("kpiServer").textContent = server;
  document.getElementById("kpiDex").textContent = `${a.dexFiles} DEX / ${a.totalEntries}`;
  document.getElementById("serverLimitCallout").classList.toggle("hidden", server === 0);

  renderFindings();
  renderOptions();
}

function renderFindings() {
  const list = document.getElementById("findingsList");
  list.innerHTML = "";
  const items = state.analysis.findings.filter(f =>
    state.findingFilter === "all" || f.bypassability === state.findingFilter
  );
  if (items.length === 0) {
    list.innerHTML = `<div class="callout">No findings in this category.</div>`;
    return;
  }
  for (const f of items) {
    const el = document.createElement("div");
    el.className = "finding";
    const badgeClass = f.bypassability === "bypassable" ? "badge-ok" : f.bypassability === "partial" ? "badge-warn" : "badge-err";
    const badgeText = f.bypassability === "bypassable" ? "Client Bypassable" : f.bypassability === "partial" ? "Partial / Heuristic" : "Server-Only";
    el.innerHTML = `
      <div class="finding-top">
        <span class="finding-title">${f.category}</span>
        <span class="badge ${badgeClass}">${badgeText}</span>
      </div>
      <div class="finding-loc">${escapeHtml(f.location)}</div>
      <div class="finding-action">${escapeHtml(f.detail)} — ${escapeHtml(f.action)}</div>
    `;
    list.appendChild(el);
  }
}

document.querySelectorAll("#findingTabs .tab").forEach(tab => {
  tab.addEventListener("click", () => {
    document.querySelectorAll("#findingTabs .tab").forEach(t => t.classList.remove("active"));
    tab.classList.add("active");
    state.findingFilter = tab.dataset.filter;
    renderFindings();
  });
});

function renderOptions() {
  const grid = document.getElementById("optionsGrid");
  grid.innerHTML = "";
  for (const opt of PATCH_OPTIONS_META) {
    const lbl = document.createElement("label");
    lbl.className = "toggle-row";
    lbl.innerHTML = `
      <span><strong>${opt.label}</strong><small>${opt.desc}</small></span>
      <input type="checkbox" ${state.options[opt.key] ? "checked" : ""}>
    `;
    lbl.querySelector("input").addEventListener("change", e => {
      state.options[opt.key] = e.target.checked;
    });
    grid.appendChild(lbl);
  }
}

function buildConfigPayload() {
  const c = byAlpha2[state.selectedCode];
  return {
    patch: "Country Restriction Bypasser",
    version: "1.0.2",
    targetApk: state.apkName || "unknown.apk",
    countryProfile: c,
    options: {
      countryCode: c.alpha2,
      ...state.options,
    },
  };
}

function buildCliCommand() {
  const c = byAlpha2[state.selectedCode];
  const opts = [
    `-O countryCode="${c.alpha2}"`,
    ...PATCH_OPTIONS_META
      .filter(o => state.options[o.key] !== o.def)
      .map(o => `-O ${o.key}=${state.options[o.key]}`),
  ].join(" \\\n  ");
  const apk = state.apkName || "target.apk";
  return `morphe-cli patch \\\n  --patches patches-1.0.2.mpp \\\n  --enable "Country Restriction Bypasser" \\\n  ${opts} \\\n  --out patched-${apk} \\\n  "${apk}"`;
}

function renderResults() {
  const a = state.analysis;
  const c = byAlpha2[state.selectedCode];
  const planned = a.findings.filter(f =>
    f.bypassability === "bypassable" && (!f.optionKey || state.options[f.optionKey])
  ).length;
  const partial = a.findings.filter(f => f.bypassability === "partial").length;
  const server = a.findings.filter(f => f.bypassability === "server").length;

  document.getElementById("resultsSubtitle").textContent =
    `Target: ${state.apkName} · Selected country: ${c.flag} ${c.name} (${c.alpha2}) · Locale ${c.locale} · TZ ${c.timezone}`;
  document.getElementById("resPlanned").textContent = state.options.dryRunAnalysisOnly ? "0 (Dry)" : planned;
  document.getElementById("resPartial").textContent = partial;
  document.getElementById("resServer").textContent = server;
  document.getElementById("resCountry").textContent = c.alpha2;

  document.getElementById("cliCommandBox").textContent = buildCliCommand();
  document.getElementById("configJsonBox").textContent = JSON.stringify(buildConfigPayload(), null, 2);
}

function downloadJson(filename, data) {
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  showToast(`Exported ${filename}`);
}

document.getElementById("copyCliBtn").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(buildCliCommand());
    showToast("CLI command copied");
  } catch (_) {
    showToast("Select and copy the command above");
  }
});

document.getElementById("downloadConfigBtn").addEventListener("click", () => {
  downloadJson(`country-bypass-config-${state.selectedCode.toLowerCase()}.json`, buildConfigPayload());
});

document.getElementById("downloadReportBtn").addEventListener("click", () => {
  downloadJson(`country-bypass-report-${state.selectedCode.toLowerCase()}.json`, {
    generatedAt: new Date().toISOString(),
    ...buildConfigPayload(),
    analysis: state.analysis,
  });
});

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, ch => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[ch]));
}

renderCountrySelector();
</script>
</body>
</html>
"""

out = HTML.replace("__COUNTRIES_JSON__", COUNTRIES_JSON)
out_path = ROOT / "companion-ui/index.html"
out_path.write_text(out, encoding="utf-8")
print(f"Built {out_path} ({len(out):,} bytes) with {len(countries)} countries.")
