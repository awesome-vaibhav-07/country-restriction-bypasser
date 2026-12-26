package app.morphe.patches.all.misc.country

import app.morphe.patcher.patch.classDefForEach
import app.morphe.patcher.patch.packageMetadata
import com.android.tools.smali.dexlib2.Opcode
import com.android.tools.smali.dexlib2.iface.ClassDef
import com.android.tools.smali.dexlib2.iface.Method
import com.android.tools.smali.dexlib2.iface.instruction.Instruction
import com.android.tools.smali.dexlib2.iface.instruction.OneRegisterInstruction
import com.android.tools.smali.dexlib2.iface.instruction.ReferenceInstruction
import com.android.tools.smali.dexlib2.iface.instruction.formats.Instruction35c
import com.android.tools.smali.dexlib2.iface.reference.MethodReference
import com.android.tools.smali.dexlib2.iface.reference.StringReference

/**
 * Static DEX analyzer that identifies country/region detection APIs,
 * configuration references, heuristic client-side eligibility checks,
 * outbound API parameters, and server-side restrictions that cannot be
 * bypassed solely via client-side patching.
 */
object CountryAnalyzer {
    private val TELEPHONY_DESCRIPTOR = "Landroid/telephony/TelephonyManager;"
    private val SUBSCRIPTION_INFO_DESCRIPTOR = "Landroid/telephony/SubscriptionInfo;"
    private val COUNTRY_DESCRIPTOR = "Landroid/location/Country;"
    private val LOCALE_DESCRIPTOR = "Ljava/util/Locale;"
    private val LOCALE_LIST_DESCRIPTOR = "Landroid/os/LocaleList;"
    private val CONFIGURATION_DESCRIPTOR = "Landroid/content/res/Configuration;"
    private val TIMEZONE_DESCRIPTOR = "Ljava/util/TimeZone;"
    private val CURRENCY_DESCRIPTOR = "Ljava/util/Currency;"
    private val SYSTEM_PROPS_DESCRIPTORS = setOf(
        "Landroid/os/SystemProperties;",
        "Lcom/android/internal/os/SystemProperties;",
    )

    private val REGION_SYSTEM_PROP_KEYS = setOf(
        "gsm.sim.operator.iso-country",
        "gsm.operator.iso-country",
        "ro.csc.countryiso_code",
        "ro.csc.sales_code",
        "ro.boot.wificountrycode",
        "ro.product.locale.region",
        "persist.sys.country",
        "persist.sys.locale",
        "ro.miui.region",
    )

    private val FRAMEWORK_PREFIXES = listOf(
        "Ljava/",
        "Ljavax/",
        "Lkotlin/",
        "Lkotlinx/",
        "Landroidx/",
        "Landroid/support/",
        "Ldalvik/",
        "Lsun/",
        "Lorg/intellij/",
        "Lorg/jetbrains/",
    )

    private val COMMON_SDK_PREFIXES = listOf(
        "Lcom/google/android/gms/",
        "Lcom/google/firebase/",
        "Lcom/google/common/",
        "Lcom/google/gson/",
        "Lcom/google/protobuf/",
        "Lcom/squareup/",
        "Lokhttp3/",
        "Lokio/",
        "Lretrofit2/",
        "Lio/reactivex/",
        "Lcom/facebook/",
        "Lcom/appsflyer/",
        "Lcom/adjust/",
        "Lcom/braze/",
        "Lcom/bumptech/",
        "Lorg/apache/",
        "Lorg/json/",
        "Lorg/slf4j/",
    )

    private val REGION_CONTEXT_KEYWORDS = listOf(
        "country", "region", "geo", "territory", "market", "storefront",
        "restrict", "block", "eligib", "availab", "allowlist", "blacklist",
        "whitelist", "sanction", "jurisdiction", "simiso", "mcc", "isocountry",
        "countryiso", "locale_country", "ipcountry",
    )

    private val ELIGIBILITY_ALLOW_NAME = Regex(
        "(?i)(is|check|can).*(country|region|geo|territory).*(allow|eligib|support|avail|valid|permit|access|enabled)"
    )
    private val ELIGIBILITY_BLOCK_NAME = Regex(
        "(?i)(is|check|has).*(country|region|geo|territory).*(block|restrict|ban|deny|forbidden|disallow|unsupported|unavailable|blacklisted)"
    )

    private val API_PARAM_MARKERS = listOf(
        "country_code", "countrycode", "gl=", "geo=", "x-country-code",
        "x-country", "x-client-info", "x-client-status",
        "x-region", "cf-ipcountry", "x-geo-country", "accept-language",
        "market_country", "storefront_country",
    )

    private val IP_GEO_MARKERS = listOf(
        "ipinfo.io", "ip-api.com", "ipapi.co", "api.ipify.org", "icanhazip.com",
        "ifconfig.me/ip", "geoip", "maxmind",
        "cdn-cgi/trace", "freegeoip", "ipgeolocation.io", "ipdata.co",
    )

    private val SERVER_BLOCK_MARKERS = listOf(
        "not_available_in_your_country",
        "not available in your country",
        "country_not_supported",
        "country not supported",
        "geo_blocked",
        "geoblocked",
        "restricted_region",
        "region_restricted",
        "unavailable for legal reasons",
        "unsupported_country",
        "/main/page_not_available",
        "notavailableactivity",
    )

    private val STANDARD_DRM_PLAYER_PREFIXES = listOf(
        "Lcom/google/android/exoplayer2/",
        "Landroidx/media3/",
        "Lcom/cicada/player/",
        "Lcom/mbridge/msdk/playercommon/exoplayer2/",
    )

    private val SERVER_GEO_HTTP_CODES = setOf(451, 471, 472)

    private val PLAY_INTEGRITY_MARKERS = listOf(
        "Lcom/google/android/play/core/integrity/",
        "SafetyNetApi",
        "requestIntegrityToken",
    )

    private val BILLING_MARKERS = listOf(
        "getBillingConfigAsync",
        "BillingConfig",
    )

    fun analyze(config: BypassConfig): AnalysisReport {
        val packageName = runCatching { packageMetadata.packageName }.getOrDefault("unknown")
        val target = config.country
        val findings = ArrayList<DetectionFinding>()
        val callSites = ArrayList<CallSiteTarget>()
        val eligibilityTargets = ArrayList<EligibilityTarget>()
        val seenServerSignals = HashSet<String>()

        var scanned = 0
        var skipped = 0

        classDefForEach { classDef ->
            val type = classDef.type
            if (isFrameworkClass(type) || (!config.includeLibraryClasses && isCommonSdkClass(type))) {
                skipped++
                return@classDefForEach
            }
            scanned++

            val classHasRegionContext = containsKeyword(type, REGION_CONTEXT_KEYWORDS) ||
                classContainsRegionStrings(classDef)

            for (method in classDef.methods) {
                val impl = method.implementation ?: continue
                val instructions = impl.instructions.toList()
                val methodSig = buildSignature(method)
                val methodHasRegionContext = classHasRegionContext ||
                    containsKeyword(method.name, REGION_CONTEXT_KEYWORDS)

                val distinctIsoCodes = HashSet<String>()
                var hasStringEquals = false
                val observedHttpCodes = HashSet<Int>()
                var callsResponseCode = false

                for (index in instructions.indices) {
                    val insn = instructions[index]

                    // Track literal HTTP geo/block status codes inside interceptor-like methods.
                    if (insn is com.android.tools.smali.dexlib2.iface.instruction.NarrowLiteralInstruction) {
                        val lit = insn.narrowLiteral
                        if (lit in SERVER_GEO_HTTP_CODES) {
                            observedHttpCodes.add(lit)
                        }
                    }

                    // 1. Inspect string literals for API params, IP geo, server errors, ISO allowlists.
                    if (insn is ReferenceInstruction && insn.reference is StringReference) {
                        val raw = (insn.reference as StringReference).string
                        val lower = raw.lowercase()

                        if (raw.length == 2 && CountryRegistry.ALL_ALPHA2_SET.contains(raw)) {
                            distinctIsoCodes.add(raw)
                        }

                        if (API_PARAM_MARKERS.any { lower.contains(it) }) {
                            val key = "API|$type|${method.name}|$raw"
                            if (seenServerSignals.add(key)) {
                                findings.add(
                                    DetectionFinding(
                                        category = DetectionCategory.API_PARAM,
                                        bypassability = Bypassability.PARTIAL,
                                        classType = type,
                                        methodName = method.name,
                                        detail = "Outbound region parameter/header marker: \"$raw\"",
                                        targetValue = target.alpha2,
                                        proposedAction = "Report only (servers frequently cross-check header/query values against client IP).",
                                        hasRegionContext = true,
                                    )
                                )
                            }
                        }

                        if (IP_GEO_MARKERS.any { lower.contains(it) }) {
                            val key = "IPGEO|$type|$raw"
                            if (seenServerSignals.add(key)) {
                                findings.add(
                                    DetectionFinding(
                                        category = DetectionCategory.IP_GEOLOCATION,
                                        bypassability = Bypassability.SERVER_ONLY,
                                        classType = type,
                                        methodName = method.name,
                                        detail = "External IP geolocation endpoint reference: \"$raw\"",
                                        proposedAction = "Cannot bypass client-side; requires network-level routing/VPN.",
                                    )
                                )
                            }
                        }

                        if (SERVER_BLOCK_MARKERS.any { lower.contains(it) }) {
                            val key = "ERR|$type|$raw"
                            if (seenServerSignals.add(key)) {
                                findings.add(
                                    DetectionFinding(
                                        category = DetectionCategory.SERVER_ERROR,
                                        bypassability = Bypassability.SERVER_ONLY,
                                        classType = type,
                                        methodName = method.name,
                                        detail = "Server geo-block message/code reference: \"$raw\"",
                                        proposedAction = "Cannot bypass server rejection exclusively by client patching.",
                                    )
                                )
                            }
                        }
                    }

                    // 2. Inspect method invocations.
                    if (insn !is ReferenceInstruction || insn.reference !is MethodReference) continue
                    val ref = insn.reference as MethodReference
                    val defining = ref.definingClass
                    val name = ref.name

                    if (defining == "Ljava/lang/String;" && (name == "equals" || name == "equalsIgnoreCase")) {
                        hasStringEquals = true
                    }
                    if (defining == "Lokhttp3/Response;" && name == "code") {
                        callsResponseCode = true
                    }

                    // Informational detection of Configuration.getLocales() / LocaleList.getDefault().
                    if ((defining == CONFIGURATION_DESCRIPTOR && name == "getLocales") ||
                        (defining == LOCALE_LIST_DESCRIPTOR && name == "getDefault")
                    ) {
                        val key = "LOCLIST|$type|${method.name}|$defining|$name"
                        if (seenServerSignals.add(key)) {
                            findings.add(
                                DetectionFinding(
                                    category = DetectionCategory.LOCALE,
                                    bypassability = Bypassability.PARTIAL,
                                    classType = type,
                                    methodName = method.name,
                                    detail = "${defining.substringAfterLast('/').removeSuffix(";")}.$name() (LocaleList object; not string-replaced)",
                                    proposedAction = "Reported only — returns LocaleList rather than String; downstream getCountry()/getLanguage() calls are targeted.",
                                    hasRegionContext = methodHasRegionContext,
                                )
                            )
                        }
                    }

                    // Server-only attestation / DRM / Play Billing signals.
                    if (PLAY_INTEGRITY_MARKERS.any { defining.startsWith(it) || name.contains(it) }) {
                        val key = "PI|$type"
                        if (seenServerSignals.add(key)) {
                            findings.add(
                                DetectionFinding(
                                    category = DetectionCategory.PLAY_INTEGRITY,
                                    bypassability = Bypassability.SERVER_ONLY,
                                    classType = type,
                                    methodName = method.name,
                                    detail = "Play Integrity / SafetyNet attestation call ($defining->$name)",
                                    proposedAction = "Not modified — server-verified cryptographic attestation.",
                                )
                            )
                        }
                        continue
                    }
                    if (defining == "Landroid/media/MediaDrm;") {
                        val isStandardPlayerInit = STANDARD_DRM_PLAYER_PREFIXES.any { type.startsWith(it) } &&
                            name != "getKeyRequest"
                        val key = "DRM|$type|$name"
                        if (seenServerSignals.add(key)) {
                            findings.add(
                                DetectionFinding(
                                    category = DetectionCategory.DRM_GEO,
                                    bypassability = if (isStandardPlayerInit) Bypassability.PARTIAL else Bypassability.SERVER_ONLY,
                                    classType = type,
                                    methodName = method.name,
                                    detail = if (isStandardPlayerInit) {
                                        "Standard player MediaDrm init ($defining->$name) — may not indicate geo-blocking"
                                    } else {
                                        "MediaDrm / Widevine license usage ($defining->$name)"
                                    },
                                    proposedAction = if (isStandardPlayerInit) {
                                        "Informational only — standard ExoPlayer/Cicada DRM support check."
                                    } else {
                                        "Not modified — DRM license servers enforce territory server-side."
                                    },
                                )
                            )
                        }
                        continue
                    }
                    if (BILLING_MARKERS.any { name.contains(it) || defining.contains(it) }) {
                        val key = "BILL|$type"
                        if (seenServerSignals.add(key)) {
                            findings.add(
                                DetectionFinding(
                                    category = DetectionCategory.PLAY_BILLING,
                                    bypassability = Bypassability.SERVER_ONLY,
                                    classType = type,
                                    methodName = method.name,
                                    detail = "Google Play Billing country lookup ($defining->$name)",
                                    proposedAction = "Not modified — billing country is tied to the Play Store account server-side.",
                                )
                            )
                        }
                        continue
                    }

                    // Client-side bypassable call sites.
                    val moveResultIdx = findImmediateMoveResultObject(instructions, index)
                    if (moveResultIdx == null) continue

                    val candidate = matchClientCall(
                        ref = ref,
                        instructions = instructions,
                        invokeIndex = index,
                        target = target,
                        methodHasRegionContext = methodHasRegionContext,
                        config = config,
                    ) ?: continue

                    val willPatch = shouldPatchCategory(candidate.category, methodHasRegionContext, config)
                    findings.add(
                        DetectionFinding(
                            category = candidate.category,
                            bypassability = Bypassability.CLIENT_BYPASSABLE,
                            classType = type,
                            methodName = method.name,
                            detail = candidate.detail,
                            targetValue = candidate.spoofValue,
                            proposedAction = if (willPatch) {
                                "Replace call result with \"${candidate.spoofValue}\""
                            } else {
                                "Detected (skipped due to selected patch options / strict region-context mode)"
                            },
                            hasRegionContext = methodHasRegionContext,
                        )
                    )

                    if (willPatch) {
                        callSites.add(
                            CallSiteTarget(
                                classType = type,
                                methodName = method.name,
                                methodSignature = methodSig,
                                instructionIndex = moveResultIdx,
                                category = candidate.category,
                                spoofValue = candidate.spoofValue,
                                detail = candidate.detail,
                            )
                        )
                    }
                }

                // 2b. Detect OkHttp interceptors checking HTTP 451 / 471 / 472 (server geo-block handler).
                if (callsResponseCode && observedHttpCodes.isNotEmpty()) {
                    val key = "HTTPBLK|$type|${method.name}"
                    if (seenServerSignals.add(key)) {
                        val codes = observedHttpCodes.sorted().joinToString(", ")
                        findings.add(
                            DetectionFinding(
                                category = DetectionCategory.SERVER_ERROR,
                                bypassability = Bypassability.SERVER_ONLY,
                                classType = type,
                                methodName = method.name,
                                detail = "HTTP interceptor handles server block status code(s): $codes",
                                proposedAction = "Cannot bypass server rejection client-side — requires an eligible exit IP.",
                            )
                        )
                    }
                }

                // 3. Heuristic detection for client-side boolean country-eligibility helpers.
                if (method.returnType == "Z" && isEligibleMethodShape(method)) {
                    val allowMatch = ELIGIBILITY_ALLOW_NAME.containsMatchIn(method.name)
                    val blockMatch = ELIGIBILITY_BLOCK_NAME.containsMatchIn(method.name)
                    val isoListCheck = distinctIsoCodes.size >= 3 && hasStringEquals && methodHasRegionContext

                    if (allowMatch || blockMatch) {
                        val forceReturn = !blockMatch
                        val reason = if (blockMatch) {
                            "Method name matches region-block check (${method.name})"
                        } else {
                            "Method name matches region-eligibility check (${method.name})"
                        }
                        findings.add(
                            DetectionFinding(
                                category = DetectionCategory.ELIGIBILITY_CHECK,
                                bypassability = Bypassability.PARTIAL,
                                classType = type,
                                methodName = method.name,
                                detail = reason,
                                targetValue = forceReturn.toString(),
                                proposedAction = if (config.patchEligibilityChecks) {
                                    "Override boolean return -> $forceReturn (experimental)"
                                } else {
                                    "Reported only (enable \"Patch heuristic eligibility checks\" to override)"
                                },
                                hasRegionContext = true,
                            )
                        )
                        if (config.patchEligibilityChecks) {
                            eligibilityTargets.add(
                                EligibilityTarget(
                                    classType = type,
                                    methodName = method.name,
                                    methodSignature = methodSig,
                                    returnValue = forceReturn,
                                    reason = reason,
                                )
                            )
                        }
                    } else if (isoListCheck) {
                        findings.add(
                            DetectionFinding(
                                category = DetectionCategory.ELIGIBILITY_CHECK,
                                bypassability = Bypassability.PARTIAL,
                                classType = type,
                                methodName = method.name,
                                detail = "Inline ISO country comparison (${distinctIsoCodes.sorted().take(6).joinToString(", ")}${if (distinctIsoCodes.size > 6) "..." else ""})",
                                proposedAction = "Not blindly overridden — review method; spoofed API inputs above usually resolve it safely.",
                                hasRegionContext = true,
                            )
                        )
                    }
                }
            }
        }

        return AnalysisReport(
            packageName = packageName,
            targetCountry = target,
            scannedClasses = scanned,
            skippedFrameworkClasses = skipped,
            findings = findings,
            callSiteTargets = callSites,
            eligibilityTargets = eligibilityTargets,
            resourceTargetsSummary = emptyList(),
        )
    }

    private data class MatchedCall(
        val category: DetectionCategory,
        val spoofValue: String,
        val detail: String,
    )

    private fun matchClientCall(
        ref: MethodReference,
        instructions: List<Instruction>,
        invokeIndex: Int,
        target: CountryProfile,
        methodHasRegionContext: Boolean,
        config: BypassConfig,
    ): MatchedCall? {
        val def = ref.definingClass
        val name = ref.name
        val ret = ref.returnType

        val isNoArgOrIntSlot = ref.parameterTypes.isEmpty() ||
            (ref.parameterTypes.size == 1 && ref.parameterTypes[0] == "I")
        if (def == TELEPHONY_DESCRIPTOR && ret == "Ljava/lang/String;" && isNoArgOrIntSlot) {
            val slotSuffix = if (ref.parameterTypes.isEmpty()) "()" else "(int)"
            return when (name) {
                "getSimCountryIso" -> MatchedCall(
                    DetectionCategory.TELEPHONY_SIM,
                    target.alpha2Lower,
                    "TelephonyManager.getSimCountryIso$slotSuffix",
                )
                "getNetworkCountryIso" -> MatchedCall(
                    DetectionCategory.TELEPHONY_SIM,
                    target.alpha2Lower,
                    "TelephonyManager.getNetworkCountryIso$slotSuffix",
                )
                "getSimOperator" -> MatchedCall(
                    DetectionCategory.TELEPHONY_SIM,
                    target.operatorNumeric,
                    "TelephonyManager.getSimOperator$slotSuffix [MCC/MNC]",
                )
                "getNetworkOperator" -> MatchedCall(
                    DetectionCategory.TELEPHONY_SIM,
                    target.operatorNumeric,
                    "TelephonyManager.getNetworkOperator$slotSuffix [MCC/MNC]",
                )
                else -> null
            }
        }

        if (def == SUBSCRIPTION_INFO_DESCRIPTOR && name == "getCountryIso" && ret == "Ljava/lang/String;") {
            return MatchedCall(
                DetectionCategory.SUBSCRIPTION,
                target.alpha2Lower,
                "SubscriptionInfo.getCountryIso()",
            )
        }

        if (def == COUNTRY_DESCRIPTOR && name == "getCountryIso" && ret == "Ljava/lang/String;") {
            return MatchedCall(
                DetectionCategory.COUNTRY_DETECTOR,
                target.alpha2,
                "Country.getCountryIso()",
            )
        }

        if (def in SYSTEM_PROPS_DESCRIPTORS && name == "get" && ret == "Ljava/lang/String;") {
            val keyArg = resolveFirstStringArg(instructions, invokeIndex) ?: return null
            if (keyArg !in REGION_SYSTEM_PROP_KEYS) return null
            val spoof = when (keyArg) {
                "persist.sys.locale" -> target.localeTag
                "gsm.sim.operator.iso-country", "gsm.operator.iso-country" -> target.alpha2Lower
                else -> target.alpha2
            }
            return MatchedCall(
                DetectionCategory.SYSTEM_PROPERTY,
                spoof,
                "SystemProperties.get(\"$keyArg\")",
            )
        }

        if (def == LOCALE_DESCRIPTOR && ret == "Ljava/lang/String;" && ref.parameterTypes.isEmpty()) {
            return when (name) {
                "getCountry" -> MatchedCall(
                    DetectionCategory.LOCALE,
                    target.alpha2,
                    "Locale.getCountry()${if (!methodHasRegionContext) " [non-region context]" else ""}",
                )
                "getISO3Country" -> MatchedCall(
                    DetectionCategory.LOCALE,
                    target.alpha3,
                    "Locale.getISO3Country()${if (!methodHasRegionContext) " [non-region context]" else ""}",
                )
                "getLanguage" -> MatchedCall(
                    DetectionCategory.LOCALE,
                    target.language,
                    "Locale.getLanguage()${if (!methodHasRegionContext) " [non-region context]" else ""}",
                )
                "toLanguageTag" -> if (methodHasRegionContext) {
                    MatchedCall(
                        DetectionCategory.LOCALE,
                        target.localeTag,
                        "Locale.toLanguageTag()",
                    )
                } else {
                    null
                }
                else -> null
            }
        }

        if (def == TIMEZONE_DESCRIPTOR && name == "getID" && ret == "Ljava/lang/String;" && ref.parameterTypes.isEmpty()) {
            return MatchedCall(
                DetectionCategory.TIMEZONE,
                target.timezone,
                "TimeZone.getID()${if (!methodHasRegionContext) " [non-region context]" else ""}",
            )
        }

        if (def == CURRENCY_DESCRIPTOR && name == "getCurrencyCode" && ret == "Ljava/lang/String;" && ref.parameterTypes.isEmpty()) {
            return MatchedCall(
                DetectionCategory.CURRENCY,
                target.currency,
                "Currency.getCurrencyCode()${if (!methodHasRegionContext) " [non-region context]" else ""}",
            )
        }

        return null
    }

    private fun shouldPatchCategory(
        category: DetectionCategory,
        methodHasRegionContext: Boolean,
        config: BypassConfig,
    ): Boolean = when (category) {
        DetectionCategory.TELEPHONY_SIM,
        DetectionCategory.SUBSCRIPTION,
        DetectionCategory.COUNTRY_DETECTOR -> config.patchTelephony

        DetectionCategory.SYSTEM_PROPERTY -> config.patchSystemProperties

        DetectionCategory.LOCALE ->
            config.patchLocale && (!config.onlyInRegionContext || methodHasRegionContext)

        DetectionCategory.TIMEZONE,
        DetectionCategory.CURRENCY ->
            config.patchTimezoneAndCurrency && (!config.onlyInRegionContext || methodHasRegionContext)

        else -> false
    }

    private fun findImmediateMoveResultObject(
        instructions: List<Instruction>,
        invokeIndex: Int,
    ): Int? {
        val next = invokeIndex + 1
        if (next >= instructions.size) return null
        val insn = instructions[next]
        return if (insn.opcode == Opcode.MOVE_RESULT_OBJECT && insn is OneRegisterInstruction && insn.registerA <= 255) {
            next
        } else {
            null
        }
    }

    /**
     * Backtracks up to 6 instructions to recover a constant string literal passed as argument 0
     * to static `SystemProperties.get(key[, default])`.
     */
    private fun resolveFirstStringArg(
        instructions: List<Instruction>,
        invokeIndex: Int,
    ): String? {
        val invoke = instructions[invokeIndex]
        if (invoke !is Instruction35c || invoke.registerCount < 1) return null
        val targetReg = invoke.registerC
        val start = (invokeIndex - 1).coerceAtLeast(0)
        val stop = (invokeIndex - 6).coerceAtLeast(0)
        for (i in start downTo stop) {
            val insn = instructions[i]
            if (insn is OneRegisterInstruction && insn.registerA == targetReg) {
                if (insn is ReferenceInstruction && insn.reference is StringReference) {
                    return (insn.reference as StringReference).string
                }
                return null
            }
        }
        return null
    }

    private fun classContainsRegionStrings(classDef: ClassDef): Boolean {
        for (method in classDef.methods) {
            val impl = method.implementation ?: continue
            for (insn in impl.instructions) {
                if (insn is ReferenceInstruction && insn.reference is StringReference) {
                    val value = (insn.reference as StringReference).string
                    if (containsKeyword(value, REGION_CONTEXT_KEYWORDS)) return true
                }
            }
        }
        return false
    }

    private fun containsKeyword(text: String, keywords: List<String>): Boolean {
        val lower = text.lowercase()
        return keywords.any { lower.contains(it) }
    }

    private fun isFrameworkClass(type: String): Boolean =
        FRAMEWORK_PREFIXES.any { type.startsWith(it) }

    private fun isCommonSdkClass(type: String): Boolean =
        COMMON_SDK_PREFIXES.any { type.startsWith(it) }

    private fun isEligibleMethodShape(method: Method): Boolean =
        method.name != "<init>" && method.name != "<clinit>" && method.parameterTypes.size <= 3

    internal fun buildSignature(method: Method): String =
        "${method.name}(${method.parameterTypes.joinToString("")})${method.returnType}"
}
