// RFID card reader: checks that its library and pin names still compile. Not a student project.
#include <BotBench.h>
#include <SPI.h>
#include <MFRC522.h>
MFRC522 reader(BB_RFID_SS, MFRC522::UNUSED_PIN);

void setup() {
  Serial.begin(115200);
  SPI.begin(BB_RFID_SCK, BB_RFID_MISO, BB_RFID_MOSI, BB_RFID_SS); reader.PCD_Init();
}

void loop() {
  if (reader.PICC_IsNewCardPresent() && reader.PICC_ReadCardSerial()) Serial.println(reader.uid.uidByte[0], HEX);
  delay(5);
}
