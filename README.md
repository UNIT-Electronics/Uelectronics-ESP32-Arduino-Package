# UNIT Electronics Arduino Package for ESP32

The **Uelectronics-ESP32 Arduino Package** brings the UNIT Electronics ESP32 boards to the Arduino IDE: the **DualMCU** line, the **UNIT PULSAR** family and the **Touch Dot ESP32-S3**. It is built on the official [Arduino core for ESP32](https://github.com/espressif/arduino-esp32) by Espressif, with the board definitions and pin maps of each UNIT board added.

## What's New in 4.0.1

- **Fix for Windows:** sketches for the RISC-V boards (PULSAR ESP32-C5, ESP32-C6, ESP32-H2 and the C3, C5, C6, H2 and P4 Dev Modules) failed with `fatal error: bits/c++config.h: No such file or directory` when the Windows user name was longer than 8 characters. See [Troubleshooting](#troubleshooting).
- Same arduino-esp32 4.0.0 core, boards and tools as 4.0.0.

## What's New in 4.0.0

- **New board: UNIT PULSAR ESP32-C5 SENSE (UE0134).** Dual-band Wi-Fi 6 (2.4 / 5 GHz), Bluetooth LE 5 and IEEE 802.15.4 (Zigbee / Thread), 8 MB flash and 8 MB PSRAM, onboard sensor block, microSD and QWIIC.
- **Core updated to arduino-esp32 4.0.0 (ESP-IDF 6.1).** Previous package versions used arduino-esp32 3.1.x (ESP-IDF 5.3), which does not support the ESP32-C5.
- **All UNIT boards regenerated on the 4.0.0 board menus**, so they get the current partition, Zigbee and debug options of their chip.
- **New generic targets:** ESP32-C5, ESP32-C6, ESP32-H2 and ESP32-P4 Dev Modules.
- **Fixes:** PULSAR ESP32-H2 now defines `ARDUINO_PULSAR_ESP32H2` (it defined the Touch Dot macro), and DualMCU-ONE uses the valid macro `ARDUINO_UNIT_DUALMCU_ONE_ESP32`.

### Breaking changes from 3.x

arduino-esp32 4.0 changes several APIs. Sketches written for 3.x may need updates:

- **Bluetooth LE was rewritten.** `#include <BLE.h>` replaces `BLEDevice.h`, `BLEServer.h` and `BLE2902.h`; objects are handles (`.` instead of `->`) and callbacks are lambdas. See the [BLE migration guide](https://github.com/espressif/arduino-esp32/blob/master/libraries/BLE/MIGRATION.md).
- **HTTPClient over HTTPS** needs a CA certificate, `useBuiltinCACertBundle()` or `setInsecure()`.
- **`ledcWrite()` full duty** is now `1 << resolution` (`256` at 8 bits, not `255`).
- **TFLiteMicro** is no longer bundled.
- **GCC 15 and C23** can break old third-party libraries.

See the full [3.x to 4.0 migration guide](https://docs.espressif.com/projects/arduino-esp32/en/latest/migration_guides/3.x_to_4.0.html).
To keep using a 3.x sketch unchanged, install version **3.1.0** of this package from the Boards Manager version selector.

## Supported Boards

### UNIT Electronics

| Board | Chip | Board ID |
|---|---|---|
| **PULSAR ESP32-C5 SENSE** | ESP32-C5 | `Uelectronics:esp32:pulsar_esp32c5` |
| **PULSAR ESP32-C6** | ESP32-C6 | `Uelectronics:esp32:pulsar_esp32c6` |
| **PULSAR ESP32H2** | ESP32-H2 | `Uelectronics:esp32:pulsar_esp32h2` |
| **Touch Dot ESP32-S3** | ESP32-S3 | `Uelectronics:esp32:touch-dot_esp32_s3` |
| **UNIT DualMCU ESP32** | ESP32 | `Uelectronics:esp32:DualMCU_ESP32` |
| **UNIT DualMCU-ONE ESP32** | ESP32 | `Uelectronics:esp32:DualMCU-ONE_ESP32` |

### Generic Targets

ESP32, ESP32-S2, ESP32-S3, ESP32-C3, ESP32-C5, ESP32-C6, ESP32-H2 and ESP32-P4 Dev Modules.

## UNIT PULSAR ESP32-C5 SENSE

The board defaults match the hardware, so no Tools menu change is needed: **8 MB flash**, **PSRAM enabled**, partition **8M with spiffs (3 MB APP)** and **USB CDC On Boot enabled**, so `Serial` prints over the USB-C port.

| Arduino name | GPIO | Use |
|---|---|---|
| `D0` / `RX`, `D1` / `TX` | 12, 11 | UART0 |
| `D2` / `RGB_BUILTIN` | 0 | WS2812 RGB LED |
| `D3` / `BTN_BUILTIN` / `BOOT_PIN` | 28 | BOOT button (strapping pin) |
| `D13` / `SCK` / `LED_BUILTIN` | 27 | SPI clock and LED |
| `D11` / `MOSI`, `D12` / `MISO` | 7, 26 | SPI (microSD and J20) |
| `D10` / `SS`, `D5` / `SDCARD_CS` | 10, 23 | J20 and microSD chip select |
| `A1`–`A6` | 1, 4, 5, 2, 3, 6 | ADC1 |
| `SDA`, `SCL` | 2, 3 | `Wire`: onboard sensors |
| `SDA_QWIIC`, `SCL_QWIIC` | 1, 6 | QWIIC connector (no onboard pull-ups) |

**I2C.** `Wire.begin()` uses the onboard sensors (LPS22HB 0x5C, VCNL4040 0x60, MMC5603NJ 0x30, FHT40 0x44, MAX17048 0x36). For QWIIC use `Wire.begin(SDA_QWIIC, SCL_QWIIC)`. On the ESP32-C5, `Wire1` is the low-power I2C and its pins are fixed to GPIO2/GPIO3, so to use the sensors and QWIIC at the same time:

```cpp
Wire1.begin();                     // onboard sensors, GPIO2/GPIO3
Wire.begin(SDA_QWIIC, SCL_QWIIC);  // QWIIC, GPIO1/GPIO6
```

Pinout, schematic and examples: [UNIT PULSAR ESP32-C5 repository](https://github.com/UNIT-Electronics-MX/unit_pulsar_esp32_c5).

## Installing via Arduino Boards Manager

1. Install [Arduino IDE](https://www.arduino.cc/en/software) 2.x.
2. Open **File > Preferences** and add this URL to **Additional boards manager URLs**:

   ```text
   https://raw.githubusercontent.com/UNIT-Electronics/Uelectronics-ESP32-Arduino-Package/main/package_Uelectronics_esp32_index.json
   ```

3. Open **Tools > Board > Boards Manager**, search for **UNIT Electronics ESP32** and install it.
4. Select your board under **Tools > Board > UNIT Electronics ESP32**.

## Troubleshooting

**A new version does not show up in the Boards Manager.** Arduino IDE 2 downloads the board indexes again only about once a day. To force it, open **File > Preferences**, click **OK** without changes and reopen the Boards Manager. If it is still missing, edit one character of any URL in **Additional boards manager URLs**, put it back and click **OK**.

**`fatal error: bits/c++config.h: No such file or directory` on Windows.** The compiler path passed the 260-character Windows limit. Install version **4.0.1** or later, which fixes it. With 4.0.0, or if it still happens with a very long user name, enable long paths in Windows. Run this once in PowerShell **as administrator**, then restart the Arduino IDE:

```powershell
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force
```

## Repository Layout

| Path | Content |
|---|---|
| `package_Uelectronics_esp32_index.json` | Boards Manager index |
| `patches/variants/` | `pins_arduino.h` of every UNIT board |
| `tools/build_package.py` | Builds the platform from an official arduino-esp32 release plus `patches/` |
| `tools/make_release.py` | Creates the release zip and adds it to the index with its size and SHA-256 |

Release archives are published as GitHub Release assets, not stored in the repository.

### Building a release

```bash
# 1. Download and extract the official core, e.g. esp32-core-4.0.0.zip
# 2. Build the platform (package version 4.0.1)
python tools/build_package.py esp32-core-4.0.0 patches out 4.0.1
# 3. Zip it and update the index. The last argument is the arduino-esp32 version,
#    needed when it differs from the package version.
python tools/make_release.py out/Uelectronics-esp32-4.0.1 package_Uelectronics_esp32_index.json \
    package_esp32_index.json out \
    https://github.com/UNIT-Electronics/Uelectronics-ESP32-Arduino-Package/releases/download/v4.0.1 4.0.0
```

`make_release.py` rewrites the whole index file. To keep the pull request diff small, paste only the new platform entry (and any new tools) into the existing file.

Before publishing, test the zip on Windows installed under `C:\Users\<user>\AppData\Local\Arduino15`, not from a short folder such as `C:\a`: path-length problems only show up there.

## Documentation

- [UNIT PULSAR ESP32-C5 SENSE](https://github.com/UNIT-Electronics-MX/unit_pulsar_esp32_c5)
- [UNIT PULSAR ESP32-C6](https://github.com/UNIT-Electronics-MX/unit_pulsar_esp32_c6)
- [UNIT PULSAR ESP32-H2](https://github.com/UNIT-Electronics-MX/unit_pulsar_esp32_h2)
- [UNIT DualMCU](https://github.com/UNIT-Electronics/DualMCU)
- [UNIT DualMCU-ONE](https://github.com/UNIT-Electronics/DualMCU-ONE)

## Licensing and Credits

Based on the [Arduino core for ESP32](https://github.com/espressif/arduino-esp32) by Espressif Systems, licensed under LGPL-2.1. Board definitions and pin maps for UNIT Electronics boards by UNIT Electronics.
