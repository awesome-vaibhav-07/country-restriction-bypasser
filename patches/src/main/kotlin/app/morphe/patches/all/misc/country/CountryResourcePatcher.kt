package app.morphe.patches.all.misc.country

import app.morphe.patcher.patch.resourceXml
import app.morphe.patcher.patch.resourceXmlOrNull
import app.morphe.patcher.xml.XmlElement
import java.util.logging.Logger

/**
 * Safely updates explicitly named country/region entries in `AndroidManifest.xml`,
 * `res/values/strings.xml`, and `res/values/bools.xml`.
 *
 * Uses only Morphe Patcher 2.9.0's `ResourceXml` / `XmlElement` APIs.
 */
object CountryResourcePatcher {
    private val MANIFEST_COUNTRY_META_KEYS = setOf(
        "country",
        "country_code",
        "default_country",
        "region",
        "region_code",
        "default_region",
        "preferred_country",
        "country_iso",
        "geo_country",
        "market_country",
        "storefront_country",
    )

    private val STRING_COUNTRY_KEYS = setOf(
        "default_country",
        "country_code",
        "default_country_code",
        "region_code",
        "default_region",
        "preferred_country",
        "country_iso",
        "geo_country",
        "market_country",
        "storefront_country",
        "sim_country_iso",
    )

    private val STRING_LOCALE_KEYS = setOf(
        "default_locale",
        "region_locale",
        "preferred_locale",
    )

    private val STRING_CURRENCY_KEYS = setOf(
        "default_currency",
        "currency_code",
        "default_currency_code",
    )

    private val BOOL_RESTRICTION_KEYS = setOf(
        "geo_restriction_enabled",
        "country_restriction_enabled",
        "region_restriction_enabled",
        "country_block_enabled",
        "region_lock_enabled",
        "enable_geo_block",
        "enable_country_check",
    )

    data class ResourcePatchSummary(
        val manifestUpdated: Int,
        val resourcesUpdated: Int,
        val notes: List<String>,
    )

    fun apply(
        report: AnalysisReport,
        config: BypassConfig,
        bytecodeResult: PatchResult,
        logger: Logger,
    ): ResourcePatchSummary {
        var manifestCount = 0
        var resourceCount = 0
        val notes = ArrayList<String>()
        val country = config.country

        if (config.patchResources) {
            // 1. AndroidManifest.xml region <meta-data> entries.
            runCatching {
                val manifest = resourceXml("AndroidManifest.xml")
                val application = manifest.elements("application").firstOrNull()
                if (application != null) {
                    for (meta in application.elements("meta-data")) {
                        val name = meta.attribute("android:name")?.trim().orEmpty()
                        val normalized = name.substringAfterLast('.').lowercase()
                        if (normalized in MANIFEST_COUNTRY_META_KEYS) {
                            val oldValue = meta.attribute("android:value").orEmpty()
                            if (oldValue != country.alpha2) {
                                meta.setAttribute("android:value", country.alpha2)
                                manifestCount++
                                notes.add("AndroidManifest.xml <meta-data name=\"$name\">: \"$oldValue\" -> \"${country.alpha2}\"")
                            }
                        }
                    }
                }
            }.onFailure { err ->
                logger.warning("Could not patch AndroidManifest.xml meta-data: ${err.message}")
            }

            // 2. res/values/strings.xml explicit country/region keys.
            runCatching {
                val stringsXml = resourceXmlOrNull("res/values/strings.xml")
                if (stringsXml != null) {
                    for (elem in stringsXml.elements("string")) {
                        val key = elem.attribute("name")?.trim()?.lowercase().orEmpty()
                        val replacement = when (key) {
                            in STRING_COUNTRY_KEYS -> country.alpha2
                            in STRING_LOCALE_KEYS -> country.localeTag
                            in STRING_CURRENCY_KEYS -> country.currency
                            else -> null
                        } ?: continue

                        val oldText = elem.text
                        if (oldText != replacement) {
                            elem.text = replacement
                            resourceCount++
                            notes.add("res/values/strings.xml [$key]: \"$oldText\" -> \"$replacement\"")
                        }
                    }
                }
            }.onFailure { err ->
                logger.warning("Could not patch res/values/strings.xml: ${err.message}")
            }

            // 3. res/values/bools.xml explicit geo-restriction flags.
            runCatching {
                val boolsXml = resourceXmlOrNull("res/values/bools.xml")
                if (boolsXml != null) {
                    for (elem in boolsXml.elements("bool")) {
                        val key = elem.attribute("name")?.trim()?.lowercase().orEmpty()
                        if (key in BOOL_RESTRICTION_KEYS && elem.text.equals("true", ignoreCase = true)) {
                            elem.text = "false"
                            resourceCount++
                            notes.add("res/values/bools.xml [$key]: \"true\" -> \"false\"")
                        }
                    }
                }
            }.onFailure { err ->
                logger.warning("Could not patch res/values/bools.xml: ${err.message}")
            }
        }

        // 4. Optional summary metadata inside AndroidManifest.xml (non-invasive audit trail).
        if (config.addReportMetadata && !config.dryRunAnalysisOnly) {
            runCatching {
                val manifest = resourceXml("AndroidManifest.xml")
                val application = manifest.elements("application").firstOrNull()
                if (application != null) {
                    setOrAppendMetaData(application, "morphe.country_bypass.country", country.alpha2)
                    setOrAppendMetaData(application, "morphe.country_bypass.alpha3", country.alpha3)
                    setOrAppendMetaData(application, "morphe.country_bypass.timezone", country.timezone)
                    setOrAppendMetaData(application, "morphe.country_bypass.currency", country.currency)
                    setOrAppendMetaData(
                        application,
                        "morphe.country_bypass.patched_sites",
                        (bytecodeResult.totalBytecodePatches + manifestCount + resourceCount).toString(),
                    )
                    setOrAppendMetaData(
                        application,
                        "morphe.country_bypass.server_only_findings",
                        report.serverOnlyCount.toString(),
                    )
                }
            }.onFailure { err ->
                logger.warning("Could not write report metadata to AndroidManifest.xml: ${err.message}")
            }
        }

        return ResourcePatchSummary(
            manifestUpdated = manifestCount,
            resourcesUpdated = resourceCount,
            notes = notes,
        )
    }

    private fun setOrAppendMetaData(application: XmlElement, name: String, value: String) {
        val existing = application.elements("meta-data").firstOrNull {
            it.attribute("android:name") == name
        }
        if (existing != null) {
            existing.setAttribute("android:value", value)
        } else {
            application.appendChild("meta-data") {
                setAttribute("android:name", name)
                setAttribute("android:value", value)
            }
        }
    }
}
