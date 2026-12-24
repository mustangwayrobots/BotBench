# For the AI helper: the student's own robot

This is where the club is heading: a robot built from the student's own parts, not on the BotBench.

- **Which ESP32:** an **ESP32-S3-DevKitC-1 with N8R2, N8R8 or N16R8** printed on its metal can. The firmware needs an S3 with 8 MB of flash or more. A plain ESP32, a C3 or a 4 MB board won't work with the firmware page. Say so before they buy anything.
- **Pins:** if it's wired differently from the BotBench, don't use the `BB_` names. Put every pin at the top of the `.ino` as a named constant with a comment (`const int LEFT_MOTOR_A = 21;  // DRV8833 IN1`), and show the student that list to check against their wires. Keep to 1, 2, 4 to 18, 21, 38 to 42, 47 and 48, or the pins in the drawings below. Touch works only on 1 to 14.
- **Power:** motors, servos and LED strips get their own 5 V supply, with GND joined to the ESP32's GND. Never run them from an ESP32 pin or its 3V3. For anything with a lithium battery, send the student to a club helper first.
- **Wiring:** give one connection per line ("DRV8833 IN1 to GPIO 21"), and tell them to unplug everything first. Each module has a drawing at `https://mustangwayrobots.github.io/BotBench/start/#circuit-<id>`. The ids: ring, buzzer, screen, servo, motor, twomotors, stepper, button, touch, joystick, knob, distance, tilt, i2c, motion, radar, rfid, weight, rover. **rover** is a whole two-wheel robot. Use this list and don't open the drawing file.
- **One part at a time:** make a small test project for each part, and put them together once each one works.
- If they found a design online, list the parts it needs, say which ones they already know from the BotBench, and say what to swap if it uses a different ESP32.
