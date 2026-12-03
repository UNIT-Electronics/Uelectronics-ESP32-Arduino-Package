"""Zip a built platform folder and add it to package_Uelectronics_esp32_index.json.

Usage:
    python make_release.py <platform dir> <current index.json> <espressif index.json> <out dir> <url base> [core version]

<platform dir>       output of build_package.py, e.g. .../Uelectronics-esp32-4.0.0
<espressif index>    package_esp32_index.json from Espressif (source of the tool entries)
<url base>           where the zip will live, e.g.
                     https://github.com/UNIT-Electronics/Uelectronics-ESP32-Arduino-Package/releases/download/v4.0.0
[core version]       arduino-esp32 release the platform was built from, when it differs
                     from the package version (e.g. package 4.0.1 built on core 4.0.0)

Writes <out dir>/Uelectronics-esp32-<version>.zip and <out dir>/package_Uelectronics_esp32_index.json.
"""
import hashlib
import json
import os
import re
import sys
import zipfile

PACKAGER = "Uelectronics"
# chip_variant-libs that are not shipped (no board in the package uses them)
SKIP_TOOLS = {"esp32s31-libs"}

BOARDS = [
    "PULSAR ESP32-C5 SENSE", "PULSAR ESP32-C6", "PULSAR ESP32-H2", "Touch Dot S3",
    "DualMCU ESP32", "DualMCU ONE ESP32",
    "ESP32 Dev Board", "ESP32-S2 Dev Board", "ESP32-S3 Dev Board", "ESP32-C3 Dev Board",
    "ESP32-C5 Dev Board", "ESP32-C6 Dev Board", "ESP32-H2 Dev Board", "ESP32-P4 Dev Board",
]


def make_zip(src, dst):
    top = os.path.basename(os.path.normpath(src))
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for root, dirs, files in os.walk(src):
            dirs.sort()
            for name in sorted(files):
                full = os.path.join(root, name)
                arc = os.path.join(top, os.path.relpath(full, src)).replace(os.sep, "/")
                info = zipfile.ZipInfo(arc, date_time=(2026, 12, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                with open(full, "rb") as f:
                    z.writestr(info, f.read())


def main(platform_dir, index_path, espressif_index, out_dir, url_base, core_version=None):
    platform_txt = open(os.path.join(platform_dir, "platform.txt"), encoding="utf-8").read()
    version = re.search(r"(?m)^version=(.+)$", platform_txt).group(1).strip()

    zip_name = f"Uelectronics-esp32-{version}.zip"
    zip_path = os.path.join(out_dir, zip_name)
    make_zip(platform_dir, zip_path)
    data = open(zip_path, "rb").read()
    sha = hashlib.sha256(data).hexdigest()

    esp = json.load(open(espressif_index, encoding="utf-8"))["packages"][0]
    upstream = next(p for p in esp["platforms"] if p["version"] == (core_version or version))

    index = json.load(open(index_path, encoding="utf-8"))
    pkg = next(p for p in index["packages"] if p["name"] == PACKAGER)
    pkg["platforms"] = [p for p in pkg["platforms"] if p["version"] != version]

    deps, have = [], {(t["name"], t["version"]) for t in pkg["tools"]}
    for dep in upstream["toolsDependencies"]:
        if dep["name"] in SKIP_TOOLS:
            continue
        if dep["packager"] != "esp32":  # e.g. arduino:dfu-util stays with its packager
            deps.append(dep)
            continue
        deps.append({"packager": PACKAGER, "name": dep["name"], "version": dep["version"]})
        if (dep["name"], dep["version"]) not in have:
            tool = next(t for t in esp["tools"] if t["name"] == dep["name"] and t["version"] == dep["version"])
            pkg["tools"].append(tool)
            have.add((dep["name"], dep["version"]))

    pkg["platforms"].insert(0, {
        "category": "Unit Electronics",
        "name": "UNIT Electronics ESP32",
        "url": f"{url_base.rstrip('/')}/{zip_name}",
        "version": version,
        "architecture": "esp32",
        "archiveFileName": zip_name,
        "boards": [{"name": b} for b in BOARDS],
        "toolsDependencies": deps,
        "help": {"online": "https://github.com/UNIT-Electronics/Uelectronics-ESP32-Arduino-Package"},
        "size": str(len(data)),
        "checksum": f"SHA-256:{sha}",
    })

    out_index = os.path.join(out_dir, "package_Uelectronics_esp32_index.json")
    with open(out_index, "w", encoding="utf-8", newline="\n") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"{zip_path}\n  size {len(data)}  SHA-256:{sha}\n  {len(deps)} tool deps\n{out_index}")


if __name__ == "__main__":
    main(*sys.argv[1:7])
