package app.morphe.patches.all.misc.country

import app.morphe.patcher.patch.classDefForEach
import app.morphe.patcher.patch.mutableClassDefBy
import app.morphe.patcher.util.proxy.mutableTypes.MutableMethod
import com.android.tools.smali.dexlib2.Opcode
import com.android.tools.smali.dexlib2.builder.MutableMethodImplementation
import com.android.tools.smali.dexlib2.builder.instruction.BuilderInstruction11n
import com.android.tools.smali.dexlib2.builder.instruction.BuilderInstruction11x
import com.android.tools.smali.dexlib2.builder.instruction.BuilderInstruction21c
import com.android.tools.smali.dexlib2.iface.ClassDef
import com.android.tools.smali.dexlib2.iface.instruction.OneRegisterInstruction
import com.android.tools.smali.dexlib2.immutable.reference.ImmutableStringReference
import java.util.logging.Logger

/**
 * Applies targeted, register-safe dexlib2 modifications identified by [CountryAnalyzer].
 *
 * Strategy:
 * - Call-site spoofing inserts `const-string vR, "<spoofValue>"` immediately after
 *   `move-result-object vR` for matched API calls. This requires zero extra registers
 *   and preserves try/catch blocks and branch targets.
 * - Optional experimental eligibility helpers replace the method body with a minimal
 *   `const/4 v0, <0|1>; return v0`.
 * - Never performs blind global string replacement of country codes.
 */
object CountryBytecodePatcher {
    fun apply(report: AnalysisReport, logger: Logger): PatchResult {
        val callsByClass = report.callSiteTargets.groupBy { it.classType }
        val eligByClass = report.eligibilityTargets.groupBy { it.classType }
        val targetClasses = (callsByClass.keys + eligByClass.keys).toSet()

        if (targetClasses.isEmpty()) {
            return PatchResult()
        }

        val matchingDefs = ArrayList<ClassDef>()
        classDefForEach { classDef ->
            if (classDef.type in targetClasses) {
                matchingDefs.add(classDef)
            }
        }

        var telephony = 0
        var subscription = 0
        var countryDetector = 0
        var sysProp = 0
        var locale = 0
        var timezone = 0
        var currency = 0
        var eligibility = 0
        var skipped = 0
        val modifiedClassNames = HashSet<String>()

        for (classDef in matchingDefs) {
            val mutableClass = mutableClassDefBy(classDef)
            val classCalls = callsByClass[classDef.type].orEmpty().groupBy { it.methodSignature }
            val classElig = eligByClass[classDef.type].orEmpty().associateBy { it.methodSignature }

            for (method in mutableClass.methods) {
                if (method !is MutableMethod) continue
                val sig = CountryAnalyzer.buildSignature(method)

                // Experimental opt-in eligibility helper override.
                val eligTarget = classElig[sig]
                if (eligTarget != null) {
                    if (overrideBooleanMethod(method, eligTarget.returnValue)) {
                        eligibility++
                        modifiedClassNames.add(classDef.type)
                    } else {
                        skipped++
                    }
                    continue
                }

                // Safe call-site result replacement.
                val targets = classCalls[sig] ?: continue
                val impl = method.implementation as? MutableMethodImplementation ?: continue
                val sorted = targets.sortedByDescending { it.instructionIndex }
                var methodModified = false

                for (target in sorted) {
                    val moveIdx = target.instructionIndex
                    if (moveIdx < 0 || moveIdx >= impl.instructions.size) {
                        skipped++
                        continue
                    }
                    val moveInsn = impl.instructions[moveIdx]
                    if (moveInsn.opcode != Opcode.MOVE_RESULT_OBJECT || moveInsn !is OneRegisterInstruction) {
                        skipped++
                        continue
                    }
                    val reg = moveInsn.registerA
                    if (reg !in 0..255) {
                        skipped++
                        continue
                    }

                    impl.addInstruction(
                        moveIdx + 1,
                        BuilderInstruction21c(
                            Opcode.CONST_STRING,
                            reg,
                            ImmutableStringReference(target.spoofValue),
                        ),
                    )
                    methodModified = true
                    when (target.category) {
                        DetectionCategory.TELEPHONY_SIM -> telephony++
                        DetectionCategory.SUBSCRIPTION -> subscription++
                        DetectionCategory.COUNTRY_DETECTOR -> countryDetector++
                        DetectionCategory.SYSTEM_PROPERTY -> sysProp++
                        DetectionCategory.LOCALE -> locale++
                        DetectionCategory.TIMEZONE -> timezone++
                        DetectionCategory.CURRENCY -> currency++
                        else -> Unit
                    }
                }

                if (methodModified) {
                    modifiedClassNames.add(classDef.type)
                }
            }
        }

        val result = PatchResult(
            telephonyPatched = telephony,
            subscriptionPatched = subscription,
            countryDetectorPatched = countryDetector,
            systemPropertyPatched = sysProp,
            localePatched = locale,
            timezonePatched = timezone,
            currencyPatched = currency,
            eligibilityPatched = eligibility,
            skippedCallSites = skipped,
            modifiedClasses = modifiedClassNames.size,
        )
        logger.info(
            "Bytecode patching complete: ${result.totalBytecodePatches} call sites/methods modified " +
                "across ${result.modifiedClasses} classes ($skipped skipped)."
        )
        return result
    }

    /**
     * Replaces a boolean method body cleanly with `const/4 v0, <0|1>; return v0`.
     * Uses `dexlib2` builders directly with register count >= max(1, existing).
     */
    private fun overrideBooleanMethod(method: MutableMethod, value: Boolean): Boolean {
        val existingImpl = method.implementation ?: return false
        val newRegCount = existingImpl.registerCount.coerceAtLeast(1)
        val newImpl = MutableMethodImplementation(newRegCount)
        newImpl.addInstruction(
            BuilderInstruction11n(
                Opcode.CONST_4,
                0,
                if (value) 1 else 0,
            )
        )
        newImpl.addInstruction(
            BuilderInstruction11x(
                Opcode.RETURN,
                0,
            )
        )
        method.setImplementation(newImpl)
        return true
    }
}
