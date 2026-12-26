package app.morphe.patches.all.misc.country

import app.morphe.patcher.patch.booleanOption
import app.morphe.patcher.patch.patch
import app.morphe.patcher.patch.stringOption
import java.util.logging.Logger

@Suppress("unused")
val countryRestrictionBypasserPatch = patch(
    name = "Country Restriction Bypasser",
    description = "Analyses the target APK for client-side country/region restrictions, logs a detailed report separating bypassable vs server-only checks, and applies targeted ISO 3166-1 spoofing.",
    default = false,
) {
    category("Region & Privacy")

    val countryCodeOption = stringOption(
        key = "countryCode",
        default = "US",
        values = CountryRegistry.buildOptionValues(),
        title = "Preferred country",
        description = "Please select your preferred country (complete ISO 3166-1 list, all 249 countries & territories).",
        required = true,
        validator = { CountryRegistry.isValid(it) },
    )

    val patchTelephonyOption = booleanOption(
        key = "patchTelephony",
        default = true,
        title = "Spoof Telephony & SIM country",
        description = "Replaces SIM/Network country ISO and operator MCC lookups (TelephonyManager, SubscriptionInfo).",
        required = false,
    )

    val patchLocaleOption = booleanOption(
        key = "patchLocale",
        default = true,
        title = "Spoof Locale country",
        description = "Spoofs Locale.getCountry()/getISO3Country() in region-check contexts (or globally if strict context mode is disabled).",
        required = false,
    )

    val patchTimezoneAndCurrencyOption = booleanOption(
        key = "patchTimezoneAndCurrency",
        default = true,
        title = "Spoof TimeZone & Currency",
        description = "Aligns TimeZone.getID() and Currency.getCurrencyCode() in region-check contexts with the selected country.",
        required = false,
    )

    val patchSystemPropertiesOption = booleanOption(
        key = "patchSystemProperties",
        default = true,
        title = "Spoof region system properties",
        description = "Replaces country-specific system property reads (gsm.sim.operator.iso-country, ro.csc.countryiso_code, etc.).",
        required = false,
    )

    val patchResourcesOption = booleanOption(
        key = "patchResources",
        default = true,
        title = "Patch manifest & resource configs",
        description = "Updates clearly identified country/region entries in AndroidManifest.xml and res/values/*.xml.",
        required = false,
    )

    val patchEligibilityChecksOption = booleanOption(
        key = "patchEligibilityChecks",
        default = false,
        title = "Patch heuristic eligibility checks",
        description = "Overrides high-confidence client-side boolean country-eligibility helpers (experimental; conservative matching).",
        required = false,
    )

    val onlyInRegionContextOption = booleanOption(
        key = "onlyInRegionContext",
        default = true,
        title = "Strict region-context targeting",
        description = "Recommended. Only patches Locale/TimeZone/Currency calls inside classes or methods that exhibit country/region context, preventing side effects in date/number formatting.",
        required = false,
    )

    val includeLibraryClassesOption = booleanOption(
        key = "includeLibraryClasses",
        default = false,
        title = "Analyze third-party SDK classes",
        description = "Scan common analytics/ad/SDK packages in addition to app packages (never patches AndroidX/Kotlin stdlib internals).",
        required = false,
    )

    val addReportMetadataOption = booleanOption(
        key = "addReportMetadata",
        default = true,
        title = "Record report metadata in manifest",
        description = "Writes summary metadata entries (target country, counts of patched vs server-only findings) into AndroidManifest.xml.",
        required = false,
    )

    val dryRunAnalysisOnlyOption = booleanOption(
        key = "dryRunAnalysisOnly",
        default = false,
        title = "Analysis report only (dry run)",
        description = "Inspect the APK and log the full analysis report without modifying any DEX bytecode or resources.",
        required = false,
    )

    execute {
        val logger = Logger.getLogger("CountryRestrictionBypasser")
        val rawCountry = countryCodeOption.value
        val selectedCountry = CountryRegistry.resolve(rawCountry)
            ?: CountryRegistry.resolve("US")
            ?: error("Unable to resolve preferred country code: $rawCountry")

        val config = BypassConfig(
            country = selectedCountry,
            patchTelephony = patchTelephonyOption.value ?: true,
            patchLocale = patchLocaleOption.value ?: true,
            patchTimezoneAndCurrency = patchTimezoneAndCurrencyOption.value ?: true,
            patchSystemProperties = patchSystemPropertiesOption.value ?: true,
            patchResources = patchResourcesOption.value ?: true,
            patchEligibilityChecks = patchEligibilityChecksOption.value ?: false,
            onlyInRegionContext = onlyInRegionContextOption.value ?: true,
            includeLibraryClasses = includeLibraryClassesOption.value ?: false,
            addReportMetadata = addReportMetadataOption.value ?: true,
            dryRunAnalysisOnly = dryRunAnalysisOnlyOption.value ?: false,
        )

        // Stage 1: Automatic application analysis.
        val report = CountryAnalyzer.analyze(config)
        CountryReportWriter.logPrePatchReport(report, config, logger)

        if (config.dryRunAnalysisOnly) {
            logger.info("Dry-run analysis complete. No bytecode or resource modifications were applied.")
            return@execute
        }

        // Stage 2: Targeted bytecode patching.
        val bytecodeResult = CountryBytecodePatcher.apply(report, logger)

        // Stage 3: Targeted manifest/resource patching & optional audit metadata.
        val resourceResult = CountryResourcePatcher.apply(report, config, bytecodeResult, logger)

        // Stage 4: Final combined report.
        val finalResult = bytecodeResult.copy(
            manifestEntriesUpdated = resourceResult.manifestUpdated,
            resourceEntriesUpdated = resourceResult.resourcesUpdated,
            resourceNotes = resourceResult.notes,
        )
        CountryReportWriter.logPostPatchReport(report, finalResult, logger)
    }
}
