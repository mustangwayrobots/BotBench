"""Checks that the places that repeat the same facts still agree: the board file, the pin names,
the AI's instructions, the example circuits and the versions."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import versions    # noqa: E402

BOARD = (ROOT / "board/botbench-s3.yaml").read_text()
HEADER = (ROOT / "lib/BotBench/src/BotBenchPins.h").read_text()
AGENTS = (ROOT / "AGENTS.md").read_text()
PINS = {name: int(value) for name, value in re.findall(r"constexpr int (BB_\w+) = (\d+);", HEADER)}


def board(module, key):
    """One number from the board file, for example board("knob", "clk")."""
    line = re.search(rf"^  {module}:\s*(.*)$", BOARD, re.M)[1]
    return int(re.search(rf"\b{key}: (\d+)", line)[1])


class Facts(unittest.TestCase):
    def test_pin_names_match_the_board_file(self):
        want = {
            "BB_SDA": ("i2c", "sda"), "BB_SCL": ("i2c", "scl"), "BB_SERVO": ("servo", "pin"),
            "BB_STEP_IN1": ("stepper", "in1"), "BB_STEP_IN2": ("stepper", "in2"),
            "BB_STEP_IN3": ("stepper", "in3"), "BB_STEP_IN4": ("stepper", "in4"),
            "BB_STEPS_PER_TURN": ("stepper", "steps_per_rev"),
            "BB_MOTOR_A": ("motor", "in1"), "BB_MOTOR_B": ("motor", "in2"),
            "BB_RING": ("led_ring", "pin"), "BB_RING_MAX_BRIGHTNESS": ("led_ring", "max_brightness"),
            "BB_BUZZER": ("buzzer", "pin"), "BB_BTN1": ("buttons", "btn1"), "BB_BTN2": ("buttons", "btn2"),
            "BB_BUMP": ("buttons", "bump"), "BB_JOY_X": ("joystick", "x"), "BB_JOY_Y": ("joystick", "y"),
            "BB_KNOB_CLK": ("knob", "clk"), "BB_KNOB_DT": ("knob", "dt"), "BB_KNOB_SW": ("knob", "sw"),
            "BB_PIR": ("pir", "pin"), "BB_LOAD_DT": ("load_cell", "dt"), "BB_LOAD_SCK": ("load_cell", "sck"),
            "BB_RFID_SS": ("spi_rfid", "ss"), "BB_RFID_SCK": ("spi_rfid", "sck"),
            "BB_RFID_MOSI": ("spi_rfid", "mosi"), "BB_RFID_MISO": ("spi_rfid", "miso"),
            "BB_RADAR_RX": ("uart_radar", "esp_rx"), "BB_RADAR_TX": ("uart_radar", "esp_tx"),
        }
        for name, (module, key) in want.items():
            self.assertEqual(PINS[name], board(module, key), name)
        pads = re.search(r"pads: \[(\d+), (\d+)\]", BOARD)
        self.assertEqual((PINS["BB_TOUCH1"], PINS["BB_TOUCH2"]), (int(pads[1]), int(pads[2])))

    def test_no_pin_is_used_twice_or_reserved(self):
        pins = [v for k, v in PINS.items() if k not in ("BB_STEPS_PER_TURN", "BB_RING_COUNT", "BB_RING_MAX_BRIGHTNESS")]
        self.assertEqual(len(pins), len(set(pins)))
        reserved = {int(x) for x in re.search(r"not_connected: \[(.*?)\]", BOARD)[1].split(",")}
        self.assertFalse(reserved & set(pins))

    def test_ai_instructions_use_the_right_pins(self):
        found = re.findall(r"`(BB_\w+)`\s+(\d+)\b", AGENTS)
        self.assertGreater(len(found), 15)
        for name, pin in found:
            self.assertEqual(PINS[name], int(pin), name)

    def test_example_circuits_use_the_right_pins(self):
        circuits = ROOT / "site/assets/circuits.js"
        if circuits.exists():
            for pin in re.findall(r"GPIO (\d+)", " ".join(re.findall(r'ask: "(.*?)"', circuits.read_text()))):
                self.assertIn(int(pin), PINS.values())

    def test_board_settings_match(self):
        self.assertEqual(re.search(r"^fqbn: (\S+)", BOARD, re.M)[1], versions.FQBN)

    def test_every_version_is_exact(self):
        for library in versions.LIBRARIES:
            self.assertRegex(library, r"^[^@]+@\d+(\.\d+)+$")
        for workflow in (ROOT / ".github/workflows").glob("*.yml"):
            for used in re.findall(r"uses: (\S+)", workflow.read_text()):
                self.assertRegex(used, r"^actions/[a-z-]+@v\d+$", "only GitHub's own steps, with a version")


if __name__ == "__main__":
    unittest.main()
