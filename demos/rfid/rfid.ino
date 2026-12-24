// RFID: tap a card or tag to see its number

#include <BotBench.h>
#include <U8g2lib.h>
#include <SPI.h>
#include <MFRC522.h>

// The screen
U8G2_SH1106_128X64_NONAME_F_HW_I2C screen(U8G2_R0, U8X8_PIN_NONE, BB_SCL, BB_SDA);

// Show a title and up to two lines of text on the screen
void show(const char *title, const String &line1, const String &line2 = "") {
  screen.clearBuffer();
  screen.setFont(u8g2_font_helvB12_tr);
  screen.drawStr(0, 14, title);
  screen.setFont(u8g2_font_6x12_tr);
  screen.drawStr(0, 36, line1.c_str());
  screen.drawStr(0, 54, line2.c_str());
  screen.sendBuffer();
}

MFRC522 reader(BB_RFID_SS, MFRC522::UNUSED_PIN);
bool found = false;

void setup() {
  Serial.begin(115200);
  Serial.println("Demo started: rfid");
  screen.begin();
  SPI.begin(BB_RFID_SCK, BB_RFID_MISO, BB_RFID_MOSI, BB_RFID_SS);
  reader.PCD_Init();
  // A missing reader answers 0x00 or 0xFF
  byte version = reader.PCD_ReadRegister(MFRC522::VersionReg);
  found = version != 0x00 && version != 0xFF;
  if (found) show("RFID", "Tap a card or tag");
  else { Serial.println("RFID reader not found"); show("RFID", "Reader not found.", "Tell a club helper."); }
}

void loop() {
  if (!found) { delay(1000); return; }
  if (!reader.PICC_IsNewCardPresent() || !reader.PICC_ReadCardSerial()) { delay(30); return; }
  // Every card has its own number
  String number;
  for (byte i = 0; i < reader.uid.size; i++) {
    char two[4];
    snprintf(two, sizeof(two), "%02X ", reader.uid.uidByte[i]);
    number += two;
  }
  Serial.println("Card " + number);
  show("RFID", "Card number:", number);
  tone(BB_BUZZER, 1200, 100);
  reader.PICC_HaltA();
  delay(500);
}
