// BotBench S3 v1.0 pin names. Pin map v13 (2026-12-06). Source: board/botbench-s3.yaml
// Board: ESP32-S3-DevKitC-1 (N8R2, N8R8 or N16R8). Never use IO19, IO20, IO35-37, IO44.
//
// MOTOR POWER: the LED ring, servo, stepper and DC motor run from the battery, through the
// MOTOR POWER switch. On a USB cable alone they get no power and do nothing, whatever the code does.
#define BOTBENCH_BOARD "BotBench S3"
#define BOTBENCH_VERSION "1.0"
#pragma once

// I2C bus: OLED 0x3C, MPU6050 0x68, VL53L0X 0x29
constexpr int BB_SDA = 11;
constexpr int BB_SCL = 10;
constexpr uint8_t BB_OLED_ADDR = 0x3C;
constexpr uint8_t BB_IMU_ADDR = 0x68;
constexpr uint8_t BB_DISTANCE_ADDR = 0x29;

// Servo (SG90). Needs MOTOR POWER.
constexpr int BB_SERVO = 12;

// Stepper (28BYJ-48 + ULN2003). Needs MOTOR POWER.
// One turn is 4096 half steps, which is what HALF4WIRE counts (it is 2048 full steps).
// With AccelStepper, pass the pins in the order IN1, IN3, IN2, IN4:
// AccelStepper s(AccelStepper::HALF4WIRE, BB_STEP_IN1, BB_STEP_IN3, BB_STEP_IN2, BB_STEP_IN4);
constexpr int BB_STEP_IN1 = 9;
constexpr int BB_STEP_IN2 = 46;
constexpr int BB_STEP_IN3 = 3;
constexpr int BB_STEP_IN4 = 8;
constexpr int BB_STEPS_PER_TURN = 4096;

// TT motor through DRV8833. Needs MOTOR POWER.
// Use analogWrite() for both pins: speed on one, 0 on the other. Both 0 = stop.
constexpr int BB_MOTOR_A = 21;
constexpr int BB_MOTOR_B = 47;

// WS2812 LED ring, 12 LEDs. Needs MOTOR POWER. Keep brightness <= 60.
constexpr int BB_RING = 45;
constexpr int BB_RING_COUNT = 12;
constexpr int BB_RING_MAX_BRIGHTNESS = 60;

// Passive buzzer (use tone())
constexpr int BB_BUZZER = 15;

// Buttons: INPUT_PULLUP, LOW = pressed.
// Button 1 is also the ESP32's BOOT button: holding it while the board powers up or resets enters upload mode.
constexpr int BB_BTN1 = 0;
constexpr int BB_BTN2 = 48;
constexpr int BB_BUMP = 17;

// Joystick: analog X/Y (its push switch is not connected)
constexpr int BB_JOY_X = 2;
constexpr int BB_JOY_Y = 1;

// KY-040 knob, switch INPUT_PULLUP
constexpr int BB_KNOB_CLK = 38;
constexpr int BB_KNOB_DT = 7;
constexpr int BB_KNOB_SW = 4;

// Touch pads: calibrate a baseline at start-up, touched = touchRead() > baseline * 1.3
constexpr int BB_TOUCH1 = 5;
constexpr int BB_TOUCH2 = 6;

// AM312 motion sensor: HIGH = motion
constexpr int BB_PIR = 18;

// HX711 load cell amplifier
constexpr int BB_LOAD_DT = 13;
constexpr int BB_LOAD_SCK = 14;

// RC522 RFID reader (SPI). RST is tied to 3V3: no reset pin.
constexpr int BB_RFID_SS = 39;
constexpr int BB_RFID_SCK = 40;
constexpr int BB_RFID_MOSI = 41;
constexpr int BB_RFID_MISO = 42;

// HLK-LD2420 radar (UART): ESP RX = 16, ESP TX = 43
// Older radars need the solder jumper on OT2 and 256000 baud.
constexpr int BB_RADAR_RX = 16;
constexpr int BB_RADAR_TX = 43;
constexpr long BB_RADAR_BAUD = 115200;
