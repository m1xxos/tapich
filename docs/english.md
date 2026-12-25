# Tapich · Build guide

[3D viewer](https://m1xxos.github.io/tapich/) · [Downloads](https://github.com/m1xxos/tapich/releases/latest) · [Wiring](../hardware/wiring.md)

Tapich is a two-button BLE keyboard for page turning in CrossPoint on the Xteink X4 Pro. This prototype uses original printable parts inspired by the Hanlinyue Free2. Physical tolerances, paired operation on the reader and battery life still need bench testing.

![Assembly](exploded.png)

## Bear keycaps

[Preview](https://m1xxos.github.io/tapich/?bear=1) · [Default pair](../models/3mf/caps/caps-bear-1.35.3mf) · [One cap](../models/stl/key-bear.stl) · [SolidCraft](../models/solidcraft/tapich-usb-bear.scasm)

## Plain keycaps

[Preview](https://m1xxos.github.io/tapich/?plain=1) · [Plain cap STL](../models/stl/key-plain.stl) · [Complete plain 3MF](../models/3mf/tapich-plain.3mf)

Print each style face down, MX socket up, without supports. Start with a smooth bed, 0.4 mm nozzle and 0.16 mm layers. Try [fit.stl](../models/stl/fit.stl) first. From the notched end, slot widths are 1.25, 1.35, 1.45 and 1.55 mm. The split stem is intentional. Test from the loosest end without forcing a tight fit. Select a [matching pair](../models/3mf/caps) or use the default 1.35 mm. The keycaps are unchanged from v0.14.

## Parts and assembly

1. Use a bare XIAO ESP32-C6, two full-height plate-mount MX switches, insulated 28–30 AWG wire, a miniature SS12D00G3 slide switch, heat shrink and PETG. See the [parts table](../README.md) for links.
2. Print the [MX plate gauge](../models/stl/mx-test.stl) and the [lock sample](../models/3mf/lock-test.3mf) in PETG first. The three holes from the notch measure 13.80, 13.85 and 14.00 mm in a 1.5 mm plate. Use the smallest width that allows the flange to seat and both tabs to expand underneath. The default plate matches the 13.80 mm square, sharp-cornered openings in [JanLunge w3by2 Pico](https://github.com/JanLunge/keyboards/tree/main/w3by2%20-%20pico). Alternate plates are plate-13.85.stl and plate-14.00.stl. Print both halves for the deeper latch and XIAO retention. The tooth engages 1.85 mm into the window. The end opening centres the USB-C shell, two rear stops resist cable insertion force, and a lid rib limits board lift. The v0.17 base keeps the switch stops and starts with a 45° chamfer blending into the rounded side. Try the [corner sample](../models/stl/edge-test.stl) at 0.15 mm layer height without supports. Check the [switch sample](../models/stl/switch-test.stl) for free travel first. The plate keeps the 1.6 mm key gap and allows more latch clearance than v0.13. Test on an empty base first. All four hooks must engage and the seam must close evenly. Try 0.15 mm layers and 3–4 walls. Print the base, upper plate face down and two keycaps. Print all styles face down with supports off. Check latch overhangs and remove stringing. Size including slider and caps is 57 × 33.45 × 37.3 mm.
3. Install Arduino ESP32 3.3.7 and NimBLE-Arduino 2.3.7. Follow the [build commands](../README.md#прошивка) with PORT set to the board serial device. Back up existing flash before writing. A merged release image is written at 0x0 and can overwrite all existing settings.
4. Disconnect power, mount switches with contacts facing away from the slider and wire D0 to the USB end button, D1 to the opposite button. Both return to GND. Check over USB first.
5. Use a protected 3.7 V 1S LiPo rated for 4.2 V charging, maximum envelope 27 × 20.5 × 6.2 mm. Check that the pack accepts the onboard charger current including tolerance (120 mA nominal on v1.0). Prefer at least 250 mA allowed charge current. Check polarity with a meter. Connect BAT+ via the switch and BAT− directly. Leave the switch on to charge. Never compress the cell or expose it to leads. Insulate solder joints with heat shrink. Monitor the first charge.

### Snap assembly

![Underside of the lid with the yellow retainer](underside.png)

1. Disconnect power. Insert both MX switches from the top of the plate, pins away from the slider. Check both retention tabs before soldering wires underneath.
2. Lift the antenna end of the XIAO about 2 mm. Insert the metal USB-C shell into the end opening, then lower the board behind the stops. The opposite bay holds the cell. For USB only, leave out the battery and slider. See the [power view](https://m1xxos.github.io/tapich/?power=1) with USB on the right, looking down through the hidden PCB. Route BAT− toward the slider wall then left to the cell. Route BAT+ right then toward the slider, then up to the switch. Bring cell positive along the wall from the left. Keep wires clear of posts and hooks. The 3.2 mm pocket was checked with 2 mm solder envelopes and 1 mm insulated leads. No dedicated JST socket space is provided. Fit the slider into the side saddle from above. Insulate switch terminals and check clearance over the battery before closing. Connect the cell last after checking polarity.
3. Lower the slide switch inside the case, feed its lever out through the 4.8 × 2.9 mm slot and lower it behind the two small lips on the shelf. Keep the leads below the rear retaining rib. Leave slack in the switch wiring. Lower the top with a 4.6 mm offset toward USB, engage all four lugs and slide away from USB until the rear tab locks. Test the empty shell first. To release, press the flush rear tab, slide the top toward USB and lift off.
4. Open [SolidCraft](../models/solidcraft/tapich-usb.scasm) and play the Page turns motion study. Steps 4 and 12 show each key depressed by 4 mm. The interference check covers 17 poses. Physical latch force, wear, wiring and actual fit still require bench testing.

## Pairing

Tapich advertises automatically on startup and wake. Open Settings → Connectivity → Bluetooth Page Turner and scan for **Tapich**. With USB at the top, press the top key for next (Down), bottom for previous (Up). Learn those actions in CrossPoint if needed. To clear all bonds, hold both keys together for five seconds until the LED stays on. Release both to restart and advertise again. Remove the old reader pairing before scanning again. The LED pulses while waiting and flashes on transmission. After 15 idle minutes either button wakes the remote. Retest both directions after reconnecting.

The [CAD generator](../cad/tapich.py) checks solid validity, component intersections and key travel. Electronics are simplified envelopes. Code is MIT licensed, hardware is CERN-OHL-P-2.0.
