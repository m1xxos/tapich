#include <Arduino.h>
#include <NimBLEDevice.h>
#include <NimBLEHIDDevice.h>
#include <esp_sleep.h>
#include <driver/rtc_io.h>
#include <atomic>
#include "Keys.h"

static_assert(D0 == 0 && D1 == 1, "Select Seeed XIAO ESP32C6");
constexpr uint32_t idleMs = 15 * 60 * 1000;
constexpr uint64_t wakePins = (1ULL << D0) | (1ULL << D1);
Keys keys;
NimBLECharacteristic *input;
std::atomic<bool> ready{false};
uint32_t lastInput, blinkUntil;
uint8_t pending;
uint32_t queuedAt;

// Standard keyboard, report ID 1. The Report Reference descriptor carries
// the ID, so notifications are 8 bytes with the first usage at offset 2.
uint8_t keyboardMap[] = {
  0x05,1, 0x09,6, 0xa1,1, 0x85,1,
  0x05,7, 0x19,0xe0, 0x29,0xe7, 0x15,0, 0x25,1,
  0x75,1, 0x95,8, 0x81,2, 0x95,1, 0x75,8, 0x81,1,
  0x95,6, 0x75,8, 0x15,0, 0x25,0x65, 0x19,0, 0x29,0x65,
  0x81,0, 0xc0
};

class Link : public NimBLEServerCallbacks, public NimBLECharacteristicCallbacks {
  void onConnect(NimBLEServer*, NimBLEConnInfo& peer) override {
    NimBLEDevice::startSecurity(peer.getConnHandle());
  }
  void onDisconnect(NimBLEServer*, NimBLEConnInfo&, int) override {
    ready = false;
    NimBLEDevice::startAdvertising();
  }
  void onSubscribe(NimBLECharacteristic*, NimBLEConnInfo&, uint16_t flags) override {
    ready = flags & 1;
  }
} linkCallbacks;

void setup() {
  for (int pin : {D0,D1}) {
    rtc_gpio_deinit((gpio_num_t)pin);
    pinMode(pin, INPUT_PULLUP);
  }
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN,HIGH);
  pinMode(3,OUTPUT); digitalWrite(3,LOW);
  delay(10);
  pinMode(14,OUTPUT); digitalWrite(14,LOW); // XIAO ceramic antenna
  Serial.begin(115200);
  NimBLEDevice::init("Tapich");
  NimBLEDevice::setSecurityAuth(true,false,true);
  NimBLEDevice::setSecurityIOCap(BLE_HS_IO_NO_INPUT_OUTPUT);
  auto server = NimBLEDevice::createServer();
  server->setCallbacks(&linkCallbacks,false);
  auto hid = new NimBLEHIDDevice(server);
  hid->setManufacturer("Tapich");
  hid->setHidInfo(0,2);
  hid->setReportMap(keyboardMap,sizeof keyboardMap);
  input = hid->getInputReport(1);
  input->setCallbacks(&linkCallbacks);
  uint8_t zero[8] = {};
  input->setValue(zero,8);
  hid->startServices();
  auto adv = NimBLEDevice::getAdvertising();
  adv->setAppearance(0x03c1);
  adv->setName("Tapich");
  adv->addServiceUUID(hid->getHidService()->getUUID());
  if (!adv->start()) {
    Serial.println("BLE advertising failed");
    delay(1500);
    ESP.restart();
  }
  lastInput = millis();
  auto wake = esp_sleep_get_ext1_wakeup_status();
  if (digitalRead(D0) && digitalRead(D1) && (wake == 1 || wake == 2)) {
    pending = wake == 1 ? Keys::Next : Keys::Previous;
    queuedAt = lastInput;
  }
  Serial.println("Tapich BLE ready");
}

void loop() {
  uint32_t now = millis();
  uint8_t raw = (!digitalRead(D1)) | ((!digitalRead(D0)) << 1);
  // USB diagnostics remain available even if a monitor opens after boot.
  if (Serial.available() && Serial.read() == '?') {
    Serial.printf("Tapich BLE advertising=%d subscribed=%d keys=%u uptime=%lu ms\n",
                  NimBLEDevice::getAdvertising()->isAdvertising(), int(ready.load()),
                  unsigned(raw), (unsigned long)now);
  }
  if (raw) lastInput = now;
  auto event = keys.update(raw, now);
  if (event == Keys::Forget) {
    auto server = NimBLEDevice::getServer();
    for (auto peer : server->getPeerDevices()) server->disconnect(peer);
    delay(150);
    NimBLEDevice::deleteAllBonds();
    digitalWrite(LED_BUILTIN,LOW);
    while (!digitalRead(D0) || !digitalRead(D1)) delay(20);
    ESP.restart();
  }
  if (event) { pending = event; queuedAt = now; }
  if (now - queuedAt > 4000) pending = 0;
  if (ready && pending) {
    uint8_t report[8] = {0,0,pending};
    if (input->notify(report,8)) {
      pending = 0;
      blinkUntil = now + 140;
      delay(35);
      report[2] = 0;
      for (int i=0; i<3 && ready && !input->notify(report,8); ++i) delay(10);
    }
  }
  bool lit = ready ? int32_t(blinkUntil-now)>0 : now%2000<75;
  digitalWrite(LED_BUILTIN, lit ? LOW : HIGH);
  if (!raw && now - lastInput >= idleMs) {
    digitalWrite(LED_BUILTIN,HIGH);
    for (int pin : {D0,D1}) {
      rtc_gpio_pullup_en((gpio_num_t)pin);
      rtc_gpio_pulldown_dis((gpio_num_t)pin);
    }
    if (esp_sleep_enable_ext1_wakeup_io(wakePins, ESP_EXT1_WAKEUP_ANY_LOW)==ESP_OK)
      esp_deep_sleep_start();
    lastInput = now;
  }
  delay(5);
}
