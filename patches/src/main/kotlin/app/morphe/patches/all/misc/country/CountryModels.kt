package app.morphe.patches.all.misc.country

/**
 * High-level category of a detected country/region check or reference.
 */
enum class DetectionCategory(val label: String) {
    TELEPHONY_SIM("Telephony / SIM Country"),
    SUBSCRIPTION("SubscriptionInfo Country"),
    COUNTRY_DETECTOR("Android CountryDetector"),
    SYSTEM_PROPERTY("System Property Region"),
    LOCALE("Locale / Language Tag"),
    TIMEZONE("TimeZone"),
    CURRENCY("Currency"),
    ELIGIBILITY_CHECK("Client Eligibility Helper"),
    API_PARAM("Outbound API Region Param/Header"),
    MANIFEST_META("AndroidManifest Region Meta-Data"),
    RESOURCE_CONFIG("Resource Config Value"),
    PLAY_INTEGRITY("Play Integrity / Attestation"),
    DRM_GEO("DRM / Widevine Geo-Check"),
    PLAY_BILLING("Play Billing Country"),
    IP_GEOLOCATION("IP Geolocation Endpoint"),
    SERVER_ERROR("Server Geo-Block Response"),
}

/**
 * Honest classification of whether a restriction can be changed by client-side patching.
 */
enum class Bypassability(val label: String) {
    CLIENT_BYPASSABLE("Client-side bypassable"),
    PARTIAL("Partial / heuristic"),
    SERVER_ONLY("Server-side only (cannot bypass client-side)"),
}

/**
 * User-configurable options resolved from Morphe patch options.
 */
data class BypassConfig(
    val country: CountryProfile,
    val patchTelephony: Boolean,
    val patchLocale: Boolean,
    val patchTimezoneAndCurrency: Boolean,
    val patchSystemProperties: Boolean,
    val patchResources: Boolean,
    val patchEligibilityChecks: Boolean,
    val onlyInRegionContext: Boolean,
    val includeLibraryClasses: Boolean,
    val addReportMetadata: Boolean,
    val dryRunAnalysisOnly: Boolean,
)

/**
 * Represents a concrete detected check/signal inside the target APK.
 */
data class DetectionFinding(
    val category: DetectionCategory,
    val bypassability: Bypassability,
    val classType: String,
    val methodName: String?,
    val detail: String,
    val targetValue: String? = null,
    val proposedAction: String,
    val hasRegionContext: Boolean = true,
)

/**
 * Pre-patch bytecode modification candidate produced by [CountryAnalyzer].
 */
data class CallSiteTarget(
    val classType: String,
    val methodName: String,
    val methodSignature: String,
    val instructionIndex: Int,
    val category: DetectionCategory,
    val spoofValue: String,
    val detail: String,
)

/**
 * Candidate boolean eligibility helper method for conservative opt-in patching.
 */
data class EligibilityTarget(
    val classType: String,
    val methodName: String,
    val methodSignature: String,
    val returnValue: Boolean,
    val reason: String,
)

/**
 * Complete static analysis report generated before applying modifications.
 */
data class AnalysisReport(
    val packageName: String,
    val targetCountry: CountryProfile,
    val scannedClasses: Int,
    val skippedFrameworkClasses: Int,
    val findings: List<DetectionFinding>,
    val callSiteTargets: List<CallSiteTarget>,
    val eligibilityTargets: List<EligibilityTarget>,
    val resourceTargetsSummary: List<String>,
) {
    val bypassableCount: Int
        get() = findings.count { it.bypassability == Bypassability.CLIENT_BYPASSABLE }

    val partialCount: Int
        get() = findings.count { it.bypassability == Bypassability.PARTIAL }

    val serverOnlyCount: Int
        get() = findings.count { it.bypassability == Bypassability.SERVER_ONLY }
}

/**
 * Post-patch execution summary.
 */
data class PatchResult(
    val telephonyPatched: Int = 0,
    val subscriptionPatched: Int = 0,
    val countryDetectorPatched: Int = 0,
    val systemPropertyPatched: Int = 0,
    val localePatched: Int = 0,
    val timezonePatched: Int = 0,
    val currencyPatched: Int = 0,
    val eligibilityPatched: Int = 0,
    val skippedCallSites: Int = 0,
    val manifestEntriesUpdated: Int = 0,
    val resourceEntriesUpdated: Int = 0,
    val modifiedClasses: Int = 0,
    val resourceNotes: List<String> = emptyList(),
) {
    val totalBytecodePatches: Int
        get() = telephonyPatched +
            subscriptionPatched +
            countryDetectorPatched +
            systemPropertyPatched +
            localePatched +
            timezonePatched +
            currencyPatched +
            eligibilityPatched

    val totalResourcePatches: Int
        get() = manifestEntriesUpdated + resourceEntriesUpdated
}
