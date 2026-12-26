package app.morphe.patches.all.misc.country

import java.util.logging.Logger

/**
 * Emits clear, structured pre-patch analysis reports and post-patch summaries.
 */
object CountryReportWriter {
    fun logPrePatchReport(report: AnalysisReport, config: BypassConfig, logger: Logger) {
        val c = report.targetCountry
        val sb = StringBuilder()
        sb.appendLine("================================================================")
        sb.appendLine(" Country Restriction Bypasser — Pre-Patch Analysis Report")
        sb.appendLine("================================================================")
        sb.appendLine(" Target package     : ${report.packageName}")
        sb.appendLine(" Preferred country  : ${c.displayLabel} | alpha-3=${c.alpha3} | num=${c.numeric}")
        sb.appendLine(" Mapped profile     : locale=${c.localeTag}, tz=${c.timezone}, currency=${c.currency}, mcc=${c.mcc}")
        sb.appendLine(" Mode               : ${if (config.dryRunAnalysisOnly) "DRY RUN (analysis only)" else "ANALYSIS + TARGETED PATCH"}")
        sb.appendLine(" Strict context     : ${config.onlyInRegionContext}")
        sb.appendLine(" Scanned classes    : ${report.scannedClasses} (skipped ${report.skippedFrameworkClasses} framework/SDK)")
        sb.appendLine("----------------------------------------------------------------")
        sb.appendLine(" Summary:")
        sb.appendLine("   • Client-side bypassable findings : ${report.bypassableCount}")
        sb.appendLine("   • Partial / heuristic findings    : ${report.partialCount}")
        sb.appendLine("   • Server-side only (NOT bypassable): ${report.serverOnlyCount}")
        sb.appendLine("   • Planned bytecode call-sites     : ${report.callSiteTargets.size}")
        sb.appendLine("   • Planned eligibility overrides   : ${report.eligibilityTargets.size}")

        if (report.findings.isEmpty()) {
            sb.appendLine()
            sb.appendLine(" No obvious client-side country/region restrictions were detected.")
            sb.appendLine(" If the app still blocks access, enforcement is likely server-side.")
        } else {
            sb.appendLine()
            sb.appendLine(" Breakdown by category:")
            report.findings.groupBy { it.category }.forEach { (cat, list) ->
                val badge = list.first().bypassability.label
                sb.appendLine("   - ${cat.label}: ${list.size} [$badge]")
            }

            val sampleClient = report.findings
                .filter { it.bypassability == Bypassability.CLIENT_BYPASSABLE }
                .take(15)
            if (sampleClient.isNotEmpty()) {
                sb.appendLine()
                sb.appendLine(" Sample client-side targets:")
                for (f in sampleClient) {
                    sb.appendLine("   * ${f.classType}->${f.methodName}: ${f.detail} => ${f.proposedAction}")
                }
            }

            val serverOnly = report.findings
                .filter { it.bypassability == Bypassability.SERVER_ONLY }
                .take(15)
            if (serverOnly.isNotEmpty()) {
                sb.appendLine()
                sb.appendLine(" Limitations (SERVER-SIDE ONLY — cannot be bypassed client-side):")
                for (f in serverOnly) {
                    sb.appendLine("   ! ${f.category.label} @ ${f.classType}->${f.methodName}: ${f.detail}")
                }
            }
        }
        sb.appendLine("================================================================")
        logger.info(sb.toString())
    }

    fun logPostPatchReport(report: AnalysisReport, result: PatchResult, logger: Logger) {
        val c = report.targetCountry
        val sb = StringBuilder()
        sb.appendLine("================================================================")
        sb.appendLine(" Country Restriction Bypasser — Patching Results")
        sb.appendLine("================================================================")
        sb.appendLine(" Applied country           : ${c.displayLabel}")
        sb.appendLine(" Modified DEX classes      : ${result.modifiedClasses}")
        sb.appendLine(" Total bytecode edits      : ${result.totalBytecodePatches}")
        sb.appendLine("   • Telephony / SIM       : ${result.telephonyPatched}")
        sb.appendLine("   • SubscriptionInfo      : ${result.subscriptionPatched}")
        sb.appendLine("   • CountryDetector       : ${result.countryDetectorPatched}")
        sb.appendLine("   • SystemProperties      : ${result.systemPropertyPatched}")
        sb.appendLine("   • Locale                : ${result.localePatched}")
        sb.appendLine("   • TimeZone              : ${result.timezonePatched}")
        sb.appendLine("   • Currency              : ${result.currencyPatched}")
        sb.appendLine("   • Eligibility helpers   : ${result.eligibilityPatched}")
        sb.appendLine(" Skipped call-sites        : ${result.skippedCallSites}")
        sb.appendLine(" Manifest meta-data edits  : ${result.manifestEntriesUpdated}")
        sb.appendLine(" Resource value edits      : ${result.resourceEntriesUpdated}")
        for (note in result.resourceNotes) {
            sb.appendLine("   * $note")
        }
        if (report.serverOnlyCount > 0) {
            sb.appendLine()
            sb.appendLine(" WARNING: ${report.serverOnlyCount} server-side restriction signal(s) were detected.")
            val hasHttpBlock = report.findings.any { it.category == DetectionCategory.SERVER_ERROR }
            if (hasHttpBlock) {
                sb.appendLine(" Server-side HTTP geo-block handler(s) detected (e.g. HTTP 451/471/472 or NotAvailable screen).")
            }
            sb.appendLine(" Client-side patching CANNOT bypass IP geolocation, server HTTP rejections,")
            sb.appendLine(" Play Integrity, Play Billing country, or DRM license-server checks.")
        }
        sb.appendLine("================================================================")
        logger.info(sb.toString())
    }
}
