"""One place for every version BotBench builds with.

Change these about once a term, and only after testing on a real board. The checks on GitHub
build one small project per module, so a version that doesn't compile shows up before students get it.
"""
import hashlib
import json

ARDUINO_CLI = "1.3.1"
# From the checksums file next to the arduino-cli release on GitHub.
ARDUINO_CLI_SHA256 = {
    "Linux_64bit": "376428d7d45be640c00812a71612e1742edc2f5f9ee3742a2d6da7870e079588",
    "Linux_ARM64": "cf4f668b1add7a20310d79e83a1f3eb148031f95e5673d9171c65f5e9a126a94",
}

# PSRAM off and 8 MB flash so one firmware runs on N8R2, N8R8 and N16R8 modules.
FQBN = "esp32:esp32:esp32s3:CDCOnBoot=cdc,FlashSize=8M,PSRAM=disabled,PartitionScheme=default_8MB"
CORE_VERSION = "3.3.0"
CORE_URL = "https://espressif.github.io/arduino-esp32/package_esp32_index.json"
# The parts of the ESP32 core an ESP32-S3 build needs. The rest (a second compiler for other
# ESP32 chips, and debuggers) is about 670 MB of the 1.55 GB download, so setup leaves it out.
CORE_TOOLS = ["esp32-arduino-libs", "esp-x32", "esptool_py", "mkspiffs", "mklittlefs"]

# Every library, including the ones another library needs (Adafruit BusIO and Unified Sensor
# are for the MPU6050). They're installed exactly as listed.
LIBRARIES = [
    "Adafruit NeoPixel@1.12.3",
    "U8g2@2.35.30",
    "ESP32Servo@3.0.6",
    "AccelStepper@1.64",
    "MFRC522@1.4.12",
    "HX711 Arduino Library@0.7.5",
    "Adafruit MPU6050@2.2.6",
    "Adafruit BusIO@1.17.4",
    "Adafruit Unified Sensor@1.1.15",
    "VL53L0X@1.3.1",
]


def signature(extra_libraries=()):
    """Changes whenever anything above, or a student's extra libraries, changes."""
    parts = [ARDUINO_CLI, CORE_VERSION, CORE_URL, CORE_TOOLS, LIBRARIES, sorted(extra_libraries)]
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:16]
