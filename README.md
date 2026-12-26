# Country Restriction Bypasser — Morphe Patch

<p align="center">
  <strong>A universal <a href="https://github.com/MorpheApp/morphe-patcher">Morphe</a> patch bundle that analyses Android APKs for country/region restrictions, honestly separates client-bypassable checks from server-side enforcement, and applies targeted ISO 3166-1 spoofing.</strong>
</p>

<p align="center">
  <img alt="Release" src="https://img.shields.io/badge/Version-1.0.2-2D5BA8?style=flat-square" />
  <img alt="Morphe Patcher" src="https://img.shields.io/badge/Morphe%20Patcher-2.9.0-6E56CF?style=flat-square" />
  <img alt="Countries" src="https://img.shields.io/badge/ISO%203166--1-249%20Countries-00B894?style=flat-square" />
  <img alt="License" src="https://img.shields.io/badge/License-GPLv3-blue?style=flat-square" />
</p>

---

## Add to Morphe Manager

<a href="https://morphe.software/add-source?github=awesome-vaibhav-07/country-restriction-bypasser">
  <img src=".github/assets/add-to-morphe.svg" alt="Add to Morphe" height="48">
</a>

Or manually add this URL in Morphe Manager under **Patch Sources**:

```text
https://github.com/awesome-vaibhav-07/country-restriction-bypasser
```

1. Open **Morphe Manager** and add the repository URL above under **Patch Sources** (or download `patches-1.0.2.mpp` from [Releases](https://github.com/awesome-vaibhav-07/country-restriction-bypasser/releases/latest)).
2. Select your target APK.
3. Enable **Country Restriction Bypasser** and pick your preferred country (`countryCode` — all 249 ISO 3166-1 countries).
4. Tap **Patch**, then install.

> [!NOTE]
> Client-side patching only changes local signals (`TelephonyManager`, `SubscriptionInfo`, `CountryDetector`, `SystemProperties`, `Locale`, `TimeZone`, `Currency`, and explicit manifest/resource entries). It **cannot** bypass restrictions enforced exclusively by a remote server via your public IP address, HTTP geo-block responses (`403`/`451`/`471`/`472`), Play Integrity, Play Billing country, or DRM license servers.

---

Includes a **Material 3 + subtle Liquid Glass companion UI** (`companion-ui/index.html`) for the full interactive workflow:

> **Select APK → Analyse Application → Select Preferred Country → Review Report → Configure & Export Patch / Morphe CLI Command**

> **Why a companion UI?** Morphe `.mpp` bundles are headless plugins executed by Morphe Manager or Morphe CLI and cannot render custom pre-patch UI screens inside Morphe Manager. Inside Morphe Manager, the patch exposes all 249 countries and toggles via standard `PatchOption`s and logs the complete analysis & result report.

## Features

- **Complete ISO 3166-1 Registry (249 countries & territories)** with alpha-2, alpha-3, numeric code, flag emoji, BCP-47 locale, language, IANA timezone, ISO 4217 currency, and primary MCC.
- **Popular countries pinned first:** United States, India, Vietnam, Singapore, China, Japan, Bangladesh — followed by all remaining countries alphabetically.
- **Static DEX, Manifest & Resource Analysis (`CountryAnalyzer.kt`):**
  - Detects `TelephonyManager` (`getSimCountryIso`, `getNetworkCountryIso`, `getSimOperator`, `getNetworkOperator`, including dual-SIM `(int)` overloads), `SubscriptionInfo.getCountryIso`, `Country.getCountryIso`, `SystemProperties.get(...)` country keys, `Locale` (`getCountry`, `getISO3Country`, `getLanguage`, `toLanguageTag`), `TimeZone`, `Currency`, and explicit `AndroidManifest.xml` / `res/values/*.xml` region entries.
  - Detects heuristic client-side eligibility helper methods, `Configuration.getLocales()` / `LocaleList.getDefault()`, and outbound API region headers (`X-Country`, `X-Client-Info`, `X-Client-Status`, `country_code`, etc.).
  - Clearly reports **server-side / non-bypassable** signals (`Play Integrity` / `SafetyNet`, `MediaDrm` / `Widevine`, `Play Billing` country, IP geolocation endpoints, and HTTP `451`/`471`/`472` / `NotAvailableActivity` geo-block handlers).
- **Targeted, Register-Safe Patching (`CountryBytecodePatcher.kt`):**
  - Inserts `const-string vR, "<value>"` immediately after `move-result-object vR` — zero extra registers required, preserving try/catch blocks and branch offsets.
  - **Strict region-context mode** (enabled by default) limits `Locale`, `TimeZone`, and `Currency` spoofing to classes/methods with region context so date/number formatting stays intact.
  - **No blind global string replacement** of two-letter country codes.
- **Dry-Run Analysis Mode** (`dryRunAnalysisOnly = true`) to inspect an APK and print the full report without altering bytecode or resources.

## Building `.mpp`

Requires JDK 21 and internet access for Gradle/Morphe dependencies (or push to GitHub to run `.github/workflows/build.yml` automatically):

```bash
./gradlew :patches:buildAndroid :patches:generatePatchesList
```

To regenerate the ISO 3166-1 dataset across Kotlin, companion UI JSON, and `patches-list.json`:

```bash
python3 scripts/generate_country_data.py
```

To run verification tests:

```bash
python3 scripts/test_analyzer.py
```

## Project Layout

```text
country-restriction-bypasser/
├── .github/assets/
│   └── add-to-morphe.svg   # Direct "Add to Morphe" poster badge
├── patches/src/main/kotlin/app/morphe/patches/all/misc/country/
│   ├── CountryData.kt
│   ├── CountryModels.kt
│   ├── CountryAnalyzer.kt
│   ├── CountryBytecodePatcher.kt
│   ├── CountryResourcePatcher.kt
│   ├── CountryReportWriter.kt
│   └── CountryRestrictionBypasserPatch.kt
├── companion-ui/
│   ├── index.html          # Standalone MD3 Liquid Glass APK Analyzer & Country Selector
│   └── countries.json      # Complete ISO 3166-1 dataset (249 entries)
├── scripts/
│   ├── build_companion_ui.py
│   ├── generate_country_data.py
│   └── test_analyzer.py
├── patches-bundle.json
├── patches-list.json
└── .github/workflows/
    ├── build.yml
    └── release.yml
```
