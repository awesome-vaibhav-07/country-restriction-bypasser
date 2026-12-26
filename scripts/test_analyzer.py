#!/usr/bin/env python3
"""Verification suite for Country Restriction Bypasser Morphe patch & companion UI."""

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POPULAR = ["US", "IN", "VN", "SG", "CN", "JP", "BD"]


def test_iso_data():
    countries = json.loads((ROOT / "companion-ui/countries.json").read_text(encoding="utf-8"))
    assert len(countries) == 249, f"Expected 249 countries, got {len(countries)}"

    a2 = [c["alpha2"] for c in countries]
    a3 = [c["alpha3"] for c in countries]
    num = [c["numeric"] for c in countries]
    names = [c["name"] for c in countries]

    assert len(set(a2)) == 249, "Duplicate alpha2"
    assert len(set(a3)) == 249, "Duplicate alpha3"
    assert len(set(num)) == 249, "Duplicate numeric"
    assert names == sorted(names, key=str.lower), "countries.json is not alphabetically sorted"
    for code in POPULAR:
        assert code in a2, f"Missing popular country: {code}"

    # Verify Kotlin registry contains all 249 entries
    kt = (ROOT / "patches/src/main/kotlin/app/morphe/patches/all/misc/country/CountryData.kt").read_text(encoding="utf-8")
    kt_matches = re.findall(r'CountryProfile\("([A-Z]{2})",', kt)
    assert len(kt_matches) == 249, f"CountryData.kt has {len(kt_matches)} entries, expected 249"
    assert kt_matches == a2, "CountryData.kt order differs from countries.json"
    print(f"[PASS] ISO 3166-1 dataset verified: {len(countries)} unique entries across JSON & Kotlin")


def test_patches_list_and_options():
    pl = json.loads((ROOT / "patches-list.json").read_text(encoding="utf-8"))
    assert pl["version"] == "1.0.2"
    assert len(pl["patches"]) == 1
    patch = pl["patches"][0]
    assert patch["name"] == "Country Restriction Bypasser"
    assert patch["compatiblePackages"] is None, "Must be universal patch (compatiblePackages = null)"

    opts = {o["key"]: o for o in patch["options"]}
    assert "countryCode" in opts
    assert len(opts["countryCode"]["values"]) == 249, "countryCode dropdown must contain all 249 countries"
    first_7_vals = list(opts["countryCode"]["values"].values())[:7]
    assert first_7_vals == POPULAR, f"Expected popular first 7 {POPULAR}, got {first_7_vals}"

    # Verify Kotlin patch exposes the exact same option keys
    patch_kt = (ROOT / "patches/src/main/kotlin/app/morphe/patches/all/misc/country/CountryRestrictionBypasserPatch.kt").read_text(encoding="utf-8")
    kt_keys = re.findall(r'key = "([^"]+)"', patch_kt)
    assert set(kt_keys) == set(opts.keys()), f"Option mismatch: kt={kt_keys} vs json={list(opts.keys())}"
    print(f"[PASS] patches-list.json & Kotlin options match ({len(opts)} options, 249 dropdown values)")


def test_kotlin_files_integrity():
    kt_dir = ROOT / "patches/src/main/kotlin/app/morphe/patches/all/misc/country"
    kt_files = sorted(kt_dir.glob("*.kt"))
    assert len(kt_files) == 7, f"Expected 7 Kotlin files, got {len(kt_files)}"

    forbidden = [
        "app.morphe.patcher.patch.document",
        "BuilderInstruction00x",
        "BuilderInstruction10x",
        "BuilderInstruction0f",
    ]
    for f in kt_files:
        text = f.read_text(encoding="utf-8")
        assert text.startswith("package app.morphe.patches.all.misc.country"), f"Bad package in {f.name}"
        for bad in forbidden:
            assert bad not in text, f"Forbidden symbol {bad} found in {f.name}"
        # Basic delimiter balance check (strip line/block comments and string literals lightly)
        stripped = re.sub(r'//.*', '', text)
        stripped = re.sub(r'/\*[\s\S]*?\*/', '', stripped)
        assert stripped.count("{") == stripped.count("}"), f"Unbalanced braces in {f.name}"
        assert stripped.count("(") == stripped.count(")"), f"Unbalanced parens in {f.name}"
        # Ensure every resourceXml / resourceXmlOrNull call is closed via .use {
        for m in re.finditer(r'\bresourceXml(?:OrNull)?\([^)]*\)\s*\??\.\s*(\w+)', stripped):
            assert m.group(1) == "use", f"Unclosed resourceXml call in {f.name}: {m.group(0)}"
        unclosed = re.findall(r'val\s+\w+\s*=\s*resourceXml(?:OrNull)?\(', stripped)
        assert not unclosed, f"resourceXml assigned without .use in {f.name}"
    print(f"[PASS] All {len(kt_files)} Kotlin patch files passed structural & API hygiene checks")


def test_companion_ui_js_syntax():
    html = (ROOT / "companion-ui/index.html").read_text(encoding="utf-8")
    assert "Please select your preferred country:" in html
    assert "__COUNTRIES_JSON__" not in html, "Placeholder not replaced in index.html"
    assert "alert(" not in html and "confirm(" not in html and "prompt(" not in html

    m = re.search(r"<script>([\s\S]*?)</script>", html)
    assert m, "Missing <script> block in index.html"
    js = m.group(1)
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tmp:
        tmp.write(js)
        tmp_path = Path(tmp.name)
    try:
        subprocess.run(["node", "--check", str(tmp_path)], check=True)
    finally:
        tmp_path.unlink(missing_ok=True)
    print(f"[PASS] companion-ui/index.html JS syntax & requirements verified ({len(html):,} bytes)")


def main():
    test_iso_data()
    test_patches_list_and_options()
    test_kotlin_files_integrity()
    test_companion_ui_js_syntax()
    print("\nAll verification checks PASSED.")


if __name__ == "__main__":
    main()
