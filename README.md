# Country Restriction Bypasser — Morphe Patch

A universal **Morphe** patch bundle (`software.morphe.patches` `2.3.1` / `morphe-patcher` `2.9.0`) that analyzes Android APKs for country and region detection mechanisms, honestly separates client-bypassable checks from server-side enforcement, and applies targeted, register-safe ISO 3166-1 spoofing.

Includes a **Material 3 + subtle Liquid Glass companion UI** (`companion-ui/index.html`) for the full interactive workflow:

> **Select APK → Analyse Application → Select Preferred Country → Review Report → Configure & Export Patch / Morphe CLI Command**

> **Why a companion UI?** Morphe `.mpp` bundles are headless plugins executed by Morphe Manager or Morphe CLI and cannot render custom pre-patch UI screens inside Morphe Manager. Inside Morphe Manager, the patch exposes all 249 countries and toggles via standard `PatchOption`s and logs the complete analysis & result report.

## Features

- **Complete ISO 3166-1 Registry (249 countries & territories)** with alpha-2, alpha-3, numeric code, flag emoji, BCP-47 locale, language, IANA timezone, ISO 4217 currency, and primary MCC.
- **Popular countries pinned first:** United States, India, Vietnam, Singapore, China, Japan, Bangladesh — followed by all remaining countries alphabetically.
- **Static DEX, Manifest & Resource Analysis (`CountryAnalyzer.kt`):**
  - Detects `TelephonyManager` (`getSimCountryIso`, `getNetworkCountryIso`, `getSimOperator`, `getNetworkOperator`), `SubscriptionInfo.getCountryIso`, `Country.getCountryIso`, `SystemProperties.get(...)` country keys, `Locale`, `TimeZone`, `Currency`, and explicit `AndroidManifest.xml` / `res/values/*.xml` region entries.
  - Detects heuristic client-side eligibility helper methods & outbound API region parameters.
  - Clearly reports **server-side / non-bypassable** signals (`Play Integrity` / `SafetyNet`, `MediaDrm` / `Widevine`, `Play Billing` country, IP geolocation endpoints, and HTTP/server geo-block responses).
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
│   ├── generate_country_data.py
│   └── test_analyzer.py
├── patches-bundle.json
├── patches-list.json
└── .github/workflows/
    ├── build.yml
    └── release.yml
```
