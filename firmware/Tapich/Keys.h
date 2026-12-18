#pragma once
#include <stdint.h>

struct Keys {
  enum Action { None, Previous = 0x52, Next = 0x51, Forget = 256 };
  uint8_t sample = 0, stable = 0;
  uint32_t changed = 0, pressed = 0;
  bool sent = false;
  Action update(uint8_t raw, uint32_t now) {
    if (sample != raw) { sample = raw; changed = now; }
    if (now - changed < 20) return None;
    if (stable != raw) {
      if (!raw) {
        auto event = sent ? None : stable == 1 ? Previous : stable == 2 ? Next : None;
        stable = 0;
        sent = false;
        return event;
      }
      if (stable && stable != raw) sent = true;
      if (raw == 3 && stable != 3) sent = false;
      stable = raw;
      pressed = now;
    }
    if (!stable || sent) return None;
    if (now - pressed < (stable == 3 ? 5000u : 65u)) return None;
    sent = true;
    return stable == 3 ? Forget : stable == 1 ? Previous : Next;
  }
};
