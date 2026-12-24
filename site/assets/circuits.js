// Example circuits for the student guide: one simple wiring drawing per BotBench module.
// Pins match lib/BotBench/src/BotBenchPins.h, so code made for the BotBench also works on a copy of the circuit.
(function (root) {
  // Colors, with fallbacks so a drawing also works as a file on its own.
  const C = { v5: "#f87171", v3: "#fbbf24", gnd: "#94a3b8", sig: "#38bdf8", line: "#cbd5e1", text: "#f8fafc", dim: "#94a3b8", box: "#0c1a2e", edge: "#3b5475" };
  const ESP = { x: 10, w: 116 }, MOD = { x: 262, w: 148 }, ROW = 28, TOP = 10, HEAD = 44;
  const R = ESP.x + ESP.w; // where wires leave the ESP32

  const T = (x, y, s, o = {}) => `<text x="${x}" y="${y}" fill="${o.c || C.text}" font-size="${o.s || 13}" font-weight="${o.b ? 700 : 500}" text-anchor="${o.a || "start"}">${s}</text>`;
  const W = (pts, c = C.line) => `<polyline points="${pts.map(p => p.join(",")).join(" ")}" fill="none" stroke="${c}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>`;
  const dot = (x, y, c) => `<circle cx="${x}" cy="${y}" r="4.5" fill="${c}"/>`;
  const box = (x, y, w, h, title) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="8" fill="${C.box}" stroke="${C.edge}" stroke-width="1.5"/>` + T(x + w / 2, y + 20, title, { a: "middle", b: 1 });
  const colorOf = (p) => p === "3V3" ? C.v3 : p === "GND" ? C.gnd : C.sig;
  const espPin = (y, p) => T(R - 8, y + 4.5, /^\d+$/.test(p) ? "GPIO " + p : p, { a: "end", c: colorOf(p) });

  // Part symbols
  const resV = (x, y, c) => W([[x, y], [x - 6, y + 4], [x + 6, y + 11], [x - 6, y + 18], [x + 6, y + 25], [x - 6, y + 32], [x, y + 36]], c);
  const resH = (x, y, c) => `<rect x="${x}" y="${y - 7}" width="36" height="14" fill="#08111f"/>` + W([[x, y], [x + 4, y - 6], [x + 11, y + 6], [x + 18, y - 6], [x + 25, y + 6], [x + 32, y - 6], [x + 36, y]], c);
  const motor = (x, y, s) => `<circle cx="${x}" cy="${y}" r="22" fill="${C.box}" stroke="${C.line}" stroke-width="2.5"/>` + T(x, y + 6, s, { a: "middle", s: 17, b: 1 });
  const svg = (h, label, body) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 ${h}" role="img" aria-label="${label}" font-family="'JetBrains Mono', ui-monospace, monospace">${body}</svg>`;

  // ESP32 on the left, module on the right, one straight wire per pin.
  // pins: [ESP32 pin, name on the module, {res}]. A pin of "" joins the wire above it.
  // power: name of the module's 5 V pin, fed by a separate 5 V supply that shares GND.
  function modular(label, o) {
    const n = o.pins.length, y = (i) => TOP + HEAD + i * ROW;
    const espH = HEAD + (n - 1) * ROW + 18;
    let s = "", bottom = TOP + espH, wires = "";
    s += box(ESP.x, TOP, ESP.w, espH, "ESP32-S3");
    if (o.power) {
      const top = bottom + 12, yMinus = top + HEAD, yPlus = yMinus + ROW, yGnd = y(o.pins.findIndex(p => p[0] === "GND"));
      s += box(ESP.x, top, ESP.w, HEAD + ROW + 18, "5 V supply");
      s += T(R - 8, yMinus + 4.5, "GND", { a: "end", c: C.gnd }) + T(R - 8, yPlus + 4.5, "+5 V", { a: "end", c: C.v5 });
      wires += W([[R, yMinus], [162, yMinus], [162, yGnd]], C.gnd) + dot(162, yGnd, C.gnd) + W([[R, yPlus], [MOD.x, yPlus]], C.v5);
      if (o.cap) {
        const m = (yGnd + yPlus) / 2;
        wires += W([[196, yGnd], [196, m - 5]], C.gnd) + W([[196, m + 5], [196, yPlus]], C.v5) + dot(196, yGnd, C.gnd) + dot(196, yPlus, C.v5) +
          W([[183, m - 5], [209, m - 5]]) + W([[183, m + 5], [209, m + 5]]) + T(200, m + 22, "+", { c: C.v5, b: 1 }) + T(214, m - 2, "1000", { s: 12 }) + T(214, m + 12, "µF", { s: 12 });
      }
      bottom = yPlus + 18;
    }
    const modH = bottom - TOP + (o.extra ? 14 : 0);
    s += box(MOD.x, TOP, MOD.w, modH, o.module);
    if (o.power) s += T(MOD.x + 8, bottom - 18 + 4.5, o.power, { c: C.v5 });
    o.pins.forEach(([p, name, opt], i) => {
      const from = p || o.pins[i - 1][0], c = colorOf(from);
      if (p) { s += espPin(y(i), p); wires += W([[R, y(i)], [MOD.x, y(i)]], c); }
      else wires += W([[162, y(i - 1)], [162, y(i)], [MOD.x, y(i)]], c) + dot(162, y(i - 1), c);
      s += T(MOD.x + 8, y(i) + 4.5, name, { c });
      if (opt && opt.res) wires += resH(176, y(i), c) + T(194, y(i) - 11, opt.res, { a: "middle", s: 12 });
    });
    let h = TOP + modH + 10;
    if (o.extra) { const e = o.extra(TOP + modH); s += e.s; h += e.h; }
    return svg(h, label, s + wires);
  }

  // Two I2C modules on the same four wires.
  function i2cBus(label) {
    const p = [["3V3", "VCC"], ["GND", "GND"], ["11", "SDA"], ["10", "SCL"]], y = (i) => TOP + HEAD + i * ROW, mh = HEAD + 3 * ROW + 18, d = mh + 16;
    let s = box(ESP.x, TOP, ESP.w, mh, "ESP32-S3") + box(MOD.x, TOP, MOD.w, mh, "Screen") + box(MOD.x, TOP + d, MOD.w, mh, "Distance");
    p.forEach(([e, m], i) => {
      const c = colorOf(e), x = 234 - i * 26;
      s += espPin(y(i), e) + T(MOD.x + 8, y(i) + 4.5, m, { c }) + T(MOD.x + 8, y(i) + d + 4.5, i ? m : "VIN", { c });
      s += W([[R, y(i)], [MOD.x, y(i)]], c) + W([[x, y(i)], [x, y(i) + d], [MOD.x, y(i) + d]], c) + dot(x, y(i), c);
    });
    return svg(TOP + d + mh + 10, label, s);
  }

  function button(label) {
    let s = box(ESP.x, 10, ESP.w, 142, "ESP32-S3") + espPin(56, "17") + espPin(130, "GND");
    s += W([[R, 56], [280, 56], [280, 72]], C.sig) + W([[R, 130], [280, 130], [280, 114]], C.gnd);
    s += W([[280, 114], [298, 76]]) + dot(280, 72, C.line) + dot(280, 114, C.line);
    return svg(164, label, s + T(312, 92, "Button", { b: 1 }) + T(312, 109, "or switch", { c: C.dim, s: 12 }));
  }

  function touch(label) {
    const s = box(ESP.x, 10, ESP.w, 92, "ESP32-S3") + espPin(62, "5") + W([[R, 62], [272, 62]], C.sig) +
      `<circle cx="300" cy="62" r="28" fill="#b4743a" stroke="#e8b27a" stroke-width="2.5"/>`;
    return svg(114, label, s + T(340, 58, "Metal", { b: 1 }) + T(340, 75, "pad", { b: 1 }));
  }

  function buzzer(label) {
    const x = 316, g = 178, gnd = 262;
    let s = box(ESP.x, 10, ESP.w, 272, "ESP32-S3") + espPin(56, "3V3") + espPin(g, "15") + espPin(gnd, "GND");
    s += W([[R, 56], [x, 56], [x, 72]], C.v3) + W([[x, 116], [x, 164]]) + W([[x, 192], [x, gnd]], C.gnd) + W([[R, gnd], [x, gnd]], C.gnd);
    // buzzer
    s += `<circle cx="${x}" cy="94" r="22" fill="${C.box}" stroke="${C.line}" stroke-width="2.5"/><circle cx="${x}" cy="94" r="4" fill="${C.line}"/>` + T(x - 30, 84, "+", { a: "end", b: 1, c: C.v3 }) + T(x - 30, 99, "Buzzer", { a: "end", b: 1 });
    // transistor: gate bar, channel, legs
    s += W([[R, g], [296, g]], C.sig) + W([[296, 163], [296, 193]]) + W([[303, 160], [303, 196]]) + W([[303, 164], [x, 164]]) + W([[303, 192], [x, 192]], C.gnd);
    s += T(326, 160, "D", { s: 12, c: C.dim }) + T(326, 203, "S", { s: 12, c: C.dim }) + T(286, 171, "G", { s: 12, c: C.dim, a: "end" }) + T(326, 182, "2N7000", { b: 1 });
    // resistor from gate to ground
    s += W([[206, g], [206, 202]], C.sig) + resV(206, 202, C.line) + W([[206, 238], [206, gnd]], C.gnd) + dot(206, g, C.sig) + dot(206, gnd, C.gnd) + T(218, 225, "10k", { s: 12 });
    return svg(292, label, s);
  }

  // Two motors under a driver whose box ends at y.
  const twoMotors = (y) => ({ h: 82, s: [["OUT1", 281], ["OUT2", 318], ["OUT3", 355], ["OUT4", 392]].map(([n, x]) => T(x, y - 7, n, { a: "middle", s: 12 }) + W([[x, y], [x, y + 38]])).join("") +
    motor(299.5, y + 50, "L") + motor(373.5, y + 50, "R") });

  // A small robot: distance sensor and two motors, with a battery box for the motors.
  function rover(label) {
    const y = (i) => TOP + HEAD + i * ROW, sensorH = HEAD + 3 * ROW + 18, top = TOP + sensorH + 16, d = (i) => top + HEAD + i * ROW;
    const espH = d(5) + 18 - TOP, bat = TOP + espH + 12, minus = bat + HEAD, plus = minus + ROW, end = plus + 32, m = twoMotors(end);
    let s = box(ESP.x, TOP, ESP.w, espH, "ESP32-S3") + box(MOD.x, TOP, MOD.w, sensorH, "Distance") + box(MOD.x, top, MOD.w, end - top, "DRV8833") + box(ESP.x, bat, ESP.w, HEAD + ROW + 18, "4 AA box");
    s += T(68, d(0) + 2, "USB cable to", { a: "middle", s: 12, c: C.dim }) + T(68, d(0) + 18, "power bank", { a: "middle", s: 12, c: C.dim });
    [["3V3", "VIN", "EEP (on)"], ["GND", "GND", "GND"], ["11", "SDA"], ["10", "SCL"]].forEach(([e, a, b], i) => {
      const c = colorOf(e), x = 214 - i * 34;
      s += espPin(y(i), e) + T(MOD.x + 8, y(i) + 4.5, a, { c }) + W([[R, y(i)], [MOD.x, y(i)]], c);
      if (b) s += T(MOD.x + 8, d(i) + 4.5, b, { c }) + W([[x, y(i)], [x, d(i)], [MOD.x, d(i)]], c) + dot(x, y(i), c);
    });
    [["21", "IN1"], ["47", "IN2"], ["13", "IN3"], ["14", "IN4"]].forEach(([e, n], i) => { s += espPin(d(i + 2), e) + T(MOD.x + 8, d(i + 2) + 4.5, n, { c: C.sig }) + W([[R, d(i + 2)], [MOD.x, d(i + 2)]], C.sig); });
    s += T(R - 8, minus + 4.5, "&#8722; black", { a: "end", c: C.gnd }) + T(R - 8, plus + 4.5, "+ red", { a: "end", c: C.v5 }) + T(MOD.x + 8, plus + 4.5, "VCC", { c: C.v5 });
    s += W([[R, minus], [180, minus], [180, d(1)]], C.gnd) + dot(180, d(1), C.gnd) + W([[R, plus], [MOD.x, plus]], C.v5);
    return svg(end + m.h, label, s + m.s);
  }

  const I2C = (v) => [["3V3", v], ["GND", "GND"], ["11", "SDA"], ["10", "SCL"]];
  const SHARE = "It can share its SDA and SCL wires with other modules. See <b>Several on 2 wires</b>.";
  const BIG = "Motors need more power than the ESP32 can give, so they get their own 5 V supply. The two <b>GND</b>s must be joined.";

  const LIST = [
    { group: "Lights and sound" },
    { id: "ring", name: "LED ring", need: "WS2812 ring, 330 Ω resistor, 1000 µF capacitor (10 V or more), 5 V supply",
      draw: (l) => modular(l, { module: "LED ring", pins: [["45", "DI (data in)", { res: "330 Ω" }], ["GND", "GND"]], power: "5V", cap: true }),
      how: "One data wire tells every light its color. The capacitor is a small energy store that keeps the 5 V steady, and the resistor protects the first light.",
      care: "The capacitor's stripe goes to GND. Backwards, it can burst. If the lights flicker, ask your AI about a \"level shifter\".",
      ask: "a WS2812 LED ring with 12 lights, data on GPIO 45" },
    { id: "buzzer", name: "Buzzer", need: "passive buzzer, 2N7000 transistor, 10k resistor",
      draw: buzzer,
      how: "The buzzer needs more current than a GPIO pin can safely give. The transistor is a switch: the pin turns it on, and it lets current flow through the buzzer. The 10k resistor keeps it off until your program starts.",
      care: "Looking at the flat side of most 2N7000s with the legs down, they are S, G, D from left to right. If yours is marked differently, check its data sheet.",
      ask: "a passive buzzer switched by a 2N7000 transistor, with its gate on GPIO 15" },
    { id: "screen", name: "Screen", need: "1.3 inch OLED screen, SH1106, 4 pins",
      draw: (l) => modular(l, { module: "Screen", pins: I2C("VCC") }),
      how: "Two wires carry everything it shows: SDA is the data and SCL keeps the time. " + SHARE,
      care: "Some screens have VCC and GND the other way round. Read the names before you plug it in.",
      ask: "a 1.3 inch SH1106 OLED screen (I2C, address 0x3C), SDA on GPIO 11 and SCL on GPIO 10" },

    { group: "Things that move" },
    { id: "servo", name: "Servo", need: "SG90 servo, 5 V supply",
      draw: (l) => modular(l, { module: "Servo", pins: [["12", "Signal (orange)"], ["GND", "GND (brown)"]], power: "+5 V (red)" }),
      how: "The signal wire tells the servo which angle to turn to. " + BIG,
      care: "Don't hold or block the arm while it's trying to turn. It gets hot.",
      ask: "an SG90 servo with its signal wire on GPIO 12" },
    { id: "motor", name: "DC motor", need: "TT gear motor, DRV8833 driver, 5 V supply",
      draw: (l) => modular(l, { module: "DRV8833", pins: [["21", "IN1"], ["47", "IN2"], ["3V3", "EEP (on)"], ["GND", "GND"]], power: "VCC",
        extra: (y) => ({ h: 72, s: T(300, y - 7, "OUT1", { a: "middle", s: 12 }) + T(372, y - 7, "OUT2", { a: "middle", s: 12 }) + W([[300, y], [300, y + 42], [314, y + 42]]) + W([[372, y], [372, y + 42], [358, y + 42]]) + motor(336, y + 42, "M") }) }),
      how: "The driver is the muscle. Your two pins tell it forward, backward or stop, and it sends the big current to the motor. " + BIG,
      care: "Never connect a motor straight to a GPIO pin. EEP wakes the driver up, and some modules call it SLP or nSLEEP.",
      ask: "a TT gear motor on a DRV8833 driver, IN1 on GPIO 21 and IN2 on GPIO 47" },
    { id: "twomotors", name: "Two motors", need: "two TT gear motors, DRV8833 driver, 5 V supply",
      draw: (l) => modular(l, { module: "DRV8833", pins: [["21", "IN1"], ["47", "IN2"], ["13", "IN3"], ["14", "IN4"], ["3V3", "EEP (on)"], ["GND", "GND"]], power: "VCC", extra: twoMotors }),
      how: "One driver can run two motors, and that's all a two-wheel robot needs. Both forward drives straight, and one forward with one back spins on the spot. " + BIG,
      care: "The second motor uses GPIO 13 and 14, the load cell's pins on your BotBench. If one wheel turns the wrong way, swap that motor's two wires.",
      ask: "two TT gear motors on one DRV8833 driver, the left motor's IN1 on GPIO 21 and IN2 on GPIO 47, the right motor's IN3 on GPIO 13 and IN4 on GPIO 14" },
    { id: "stepper", name: "Stepper", need: "28BYJ-48 stepper motor, ULN2003 driver, 5 V supply",
      draw: (l) => modular(l, { module: "ULN2003", pins: [["9", "IN1"], ["46", "IN2"], ["3", "IN3"], ["8", "IN4"], ["GND", "&#8722; (GND)"]], power: "+ (5 V)",
        extra: (y) => ({ h: 72, s: W([[326, y], [326, y + 24]]) + W([[331, y], [331, y + 24]]) + W([[336, y], [336, y + 24]]) + W([[341, y], [341, y + 24]]) + W([[346, y], [346, y + 24]]) + motor(336, y + 42, "M") + T(304, y + 38, "Motor plug", { a: "end", s: 12, c: C.dim }) + T(304, y + 53, "fits one way", { a: "end", s: 12, c: C.dim }) }) }),
      how: "The driver switches four coils in turn, and each switch moves the motor one tiny step. That's how it can stop at an exact spot. " + BIG,
      care: "Ask your AI to turn the coils off when the motor isn't moving, or it gets hot.",
      ask: "a 28BYJ-48 stepper on a ULN2003 driver, IN1 to IN4 on GPIO 9, 46, 3 and 8" },

    { group: "Things you press and turn" },
    { id: "button", name: "Button", need: "any push button or bump switch",
      draw: button,
      how: "Pressing the button connects the pin to GND, and the ESP32 notices. Every simple switch works this way, including the bump switch.",
      care: "A 4-leg button has legs that are joined in pairs. If it always looks pressed, turn it a quarter turn.",
      ask: "a button between GPIO 17 and GND, using the built-in pull-up" },
    { id: "touch", name: "Touch pad (T1, T2)", need: "a coin, foil or any piece of metal, and one wire",
      draw: touch,
      how: "The ESP32-S3 can feel a finger near a piece of metal. Your BotBench also has a 510 Ω resistor in each pad's wire, which protects the pin from static shocks. A test at home works without it.",
      care: "Only GPIO 1 to 14 can do this. Keep the wire short, and don't touch the pad while the board starts.",
      ask: "a touch pad on GPIO 5 that measures its untouched value at start-up" },
    { id: "joystick", name: "Joystick", need: "thumb joystick module",
      draw: (l) => modular(l, { module: "Joystick", pins: [["3V3", "+5V"], ["GND", "GND"], ["2", "VRx"], ["1", "VRy"]] }),
      how: "Each direction gives a voltage that changes as you push. The ESP32 reads it as a number, with the middle at about half.",
      care: "The module says <b>+5V</b>, but connect it to <b>3V3</b>. With 5 V it could damage the ESP32's pins.",
      ask: "a joystick with VRx on GPIO 2 and VRy on GPIO 1, powered from 3.3 V" },
    { id: "knob", name: "Knob", need: "KY-040 rotary encoder module",
      draw: (l) => modular(l, { module: "Knob", pins: [["3V3", "+"], ["GND", "GND"], ["4", "SW (push)"], ["7", "DT"], ["38", "CLK"]] }),
      how: "CLK and DT click on and off as you turn. Which one clicks first tells the ESP32 which way you turned. SW is the push button.",
      care: "Connect <b>+</b> to <b>3V3</b>, not 5 V.",
      ask: "a KY-040 knob with CLK on GPIO 38, DT on GPIO 7 and SW on GPIO 4" },

    { group: "Sensors" },
    { id: "distance", name: "Distance", need: "VL53L0X distance sensor",
      draw: (l) => modular(l, { module: "Distance", pins: I2C("VIN") }),
      how: "It times a flash of invisible laser light to measure from about 3 cm to 120 cm. " + SHARE,
      care: "Peel the clear film off the sensor. The XSHUT and GPIO1 pins can stay empty.",
      ask: "a VL53L0X distance sensor (I2C, address 0x29), SDA on GPIO 11 and SCL on GPIO 10" },
    { id: "tilt", name: "Tilt", need: "MPU6050 motion sensor (GY-521)",
      draw: (l) => modular(l, { module: "Tilt", pins: I2C("VCC") }),
      how: "It feels which way is down and how fast it's turning. " + SHARE,
      care: "Fix it firmly to your robot. The other four pins can stay empty.",
      ask: "an MPU6050 tilt sensor (I2C, address 0x68), SDA on GPIO 11 and SCL on GPIO 10" },
    { id: "i2c", name: "Several on 2 wires", need: "two or more I2C modules, such as the screen, distance and tilt sensors",
      draw: i2cBus,
      how: "Modules with SDA and SCL pins can all share the same wires. This is called I2C. Each module has its own address, like houses on one street, so add as many different ones as you like.",
      care: "Two modules with the same address clash. Ask your AI to check before you buy two of the same sensor.",
      ask: "a screen (0x3C) and a VL53L0X distance sensor (0x29) sharing I2C, SDA on GPIO 11 and SCL on GPIO 10" },
    { id: "motion", name: "Motion (PIR)", need: "AM312 motion sensor",
      draw: (l) => modular(l, { module: "Motion", pins: [["3V3", "VIN (+)"], ["18", "OUT"], ["GND", "GND (&#8722;)"]] }),
      how: "It sees the heat of a person moving, and turns its OUT pin on.",
      care: "Give it about 30 seconds to settle after you switch it on.",
      ask: "an AM312 motion sensor with OUT on GPIO 18" },
    { id: "radar", name: "Radar", need: "HLK-LD2420 presence radar",
      draw: (l) => modular(l, { module: "Radar", pins: [["3V3", "3V3"], ["GND", "GND"], ["16", "OT1"], ["43", "RX"]] }),
      how: "It uses radio waves to notice a person, even one sitting still. It talks to the ESP32 in messages: OT1 sends them and RX receives them.",
      care: "Use 3V3 only, never 5 V. Older radars send on <b>OT2</b> instead, so if you hear nothing, tell your AI and try that pin.",
      ask: "an HLK-LD2420 radar at 115200 baud, its OT1 on GPIO 16 and its RX on GPIO 43" },
    { id: "rfid", name: "RFID card reader", need: "RC522 RFID reader and a card or tag",
      draw: (l) => modular(l, { module: "RC522", pins: [["3V3", "3.3V"], ["", "RST"], ["GND", "GND"], ["42", "MISO"], ["41", "MOSI"], ["40", "SCK"], ["39", "SDA (SS)"]] }),
      how: "It powers the card through the air and reads its number. Your program can then do something different for each card.",
      care: "Use 3V3 only. 5 V destroys it. Keep metal away from the reader. The IRQ pin can stay empty.",
      ask: "an RC522 RFID reader, SS on GPIO 39, SCK on 40, MOSI on 41, MISO on 42, and RST tied to 3.3 V" },
    { id: "weight", name: "Load cell (weight)", need: "load cell and HX711 amplifier",
      draw: (l) => modular(l, { module: "HX711", pins: [["3V3", "VCC"], ["GND", "GND"], ["13", "DT"], ["14", "SCK"]],
        extra: (y) => ({ h: 92, s: [["E+", "Red"], ["E&#8722;", "Blk"], ["A&#8722;", "Wht"], ["A+", "Grn"]].map(([a, b], i) => { const x = 282 + i * 36; return T(x, y - 7, a, { a: "middle", s: 12 }) + W([[x, y], [x, y + 28]]) + T(x, y + 46, b, { a: "middle", s: 12, c: C.dim }); }).join("") + `<rect x="262" y="${y + 28}" width="148" height="56" rx="8" fill="none" stroke="${C.edge}" stroke-width="1.5"/>` + T(336, y + 71, "Load cell", { a: "middle", b: 1 }) }) }),
      how: "The metal bar bends a tiny bit under weight. The amplifier makes that tiny signal big enough to read.",
      care: "Wire colors can differ, so check your load cell's page. If the weight goes down when you push, swap the white and green wires.",
      ask: "a load cell on an HX711, DT on GPIO 13 and SCK on GPIO 14, that I need to calibrate with a known weight" },

    { group: "Put it together" },
    { id: "rover", name: "Small rover", need: "DRV8833 driver, VL53L0X distance sensor, two TT gear motors with wheels, a 4 AA battery box with a switch, a small USB power bank, a small swivel wheel or ball, jumper wires and a robot chassis",
      draw: rover,
      how: "The distance sensor is the robot's eyes, the ESP32 decides, and the driver turns the two wheels. The AA batteries run the motors and the power bank runs the ESP32, so a hard-working motor can't restart the program. The two <b>GND</b>s must be joined.",
      care: "Keep the wheels off the table for the first test. Turn the battery box off before you change a wire or plug into your Chromebook. Some power banks switch off when so little power is used, so try another one if the ESP32 stops after a minute.",
      steps: ["Find a chassis. Search a 3D-print site such as Printables for \"2WD TT motor robot chassis\", or cut one from stiff cardboard.",
        "Try each part by itself first: <a href=\"#circuit-distance\">Distance</a>, then <a href=\"#circuit-twomotors\">Two motors</a>.",
        "Unplug everything, wire it like the drawing, and ask a club helper to check it.",
        "Put the program on with the wheels off the table. Swap a motor's two wires if it turns the wrong way.",
        "Put it on the floor, and change one thing at a time with your AI."],
      ask: "a VL53L0X distance sensor (SDA on GPIO 11, SCL on GPIO 10) and two TT gear motors on a DRV8833 driver, the left motor's IN1 on GPIO 21 and IN2 on GPIO 47, the right motor's IN3 on GPIO 13 and IN4 on GPIO 14",
      make: "Make a small robot that waits 3 seconds, drives forward slowly, and backs up and turns when something is closer than 20 cm. Stop the motors if the distance sensor doesn't answer, and stop everything after 30 seconds." }
  ];

  root.BB_CIRCUITS = LIST;
  root.bbDrawCircuit = (c) => c.draw("Wiring drawing: " + c.name + " and ESP32-S3");
})(typeof window !== "undefined" ? window : globalThis);
