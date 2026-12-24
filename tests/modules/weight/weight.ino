// Load cell: checks that its library and pin names still compile. Not a student project.
#include <BotBench.h>
#include <HX711.h>
HX711 scale;

void setup() {
  Serial.begin(115200);
  scale.begin(BB_LOAD_DT, BB_LOAD_SCK);
}

void loop() {
  if (scale.is_ready()) Serial.println(scale.read());
  delay(5);
}
