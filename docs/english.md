# Tapich · Build guide

[3D viewer](https://m1xxos.github.io/tapich/) · [Downloads](https://github.com/m1xxos/tapich/releases/latest) · [Wiring](../hardware/wiring.md)

Tapich is a two-button BLE keyboard for page turning in CrossPoint on the Xteink X4 Pro. This prototype uses original printable parts inspired by the Hanlinyue Free2. Physical tolerances, paired operation on the reader and battery life still need bench testing.

![Assembly](exploded.png)

## Plain keycaps

[Preview](https://m1xxos.github.io/tapich/?plain=1) · [Plain cap STL](../models/stl/key-plain.stl) · [Complete plain 3MF](../models/3mf/tapich-plain.3mf)

Choose either set. Print two plain caps flat side down with the MX socket facing up. Try printing without supports. The engraved cap instructions below apply only to the frog version.

## Parts and assembly

1. Use a bare XIAO ESP32-C6, two full-height plate-mount MX switches, insulated 28–30 AWG wire, a miniature SS12D00G3 slide switch, heat shrink and PETG. See the [parts table](../README.md) for links.
2. Start with [mx-test.3mf](../models/3mf/mx-test.3mf). With power disconnected, insert one wired MX from underneath the seat. Bring the leads through the open edge of the clip and snap it under all four hooks. Verify retention, solder clearance and full key travel. Release by spreading the hooks outwards. The separate fit gauge checks only the key socket (1.20, 1.30 and 1.40 mm from the notch). For a v0.8 upgrade print the [new base, lid and release key](../models/3mf/lid-upgrade.3mf). For older versions use the full v0.9 kit. Print the key with its two pads up. Try opening the empty case before installing electronics. Use 0.16 mm layers and 3–4 walls. Print frog faces up with bed supports under the roof and socket rim, keeping the cross clear. Overall dimensions are 57 × 33.2 × 40 mm.
3. Install Arduino ESP32 3.3.7 and NimBLE-Arduino 2.3.7. Follow the [build commands](../README.md#прошивка) with PORT set to the board serial device. Back up existing flash before writing. A merged release image is written at 0x0 and can overwrite all existing settings.
4. Disconnect power, mount switches with contacts facing away from the slider and wire D0 to the USB end button, D1 to the opposite button. Both return to GND. Check over USB first.
5. Use a protected 3.7 V 1S LiPo rated for 4.2 V charging, maximum envelope 27 × 20.5 × 6.2 mm. Check that the pack accepts the onboard charger current including tolerance (120 mA nominal on v1.0). Prefer at least 250 mA allowed charge current. Check polarity with a meter. Connect BAT+ via the switch and BAT− directly. Leave the switch on to charge. Never compress the cell or expose it to leads. Insulate solder joints with heat shrink. Monitor the first charge.

### Snap assembly

![Underside of the lid with the yellow retainer](underside.png)

1. Disconnect power. Insert both wired MX switches from the underside of the lid, pins away from the slider. Slip the wires into the open slots in the keeper. The solid rail faces the slider and the centre foot points down toward the base. Snap the keeper under the four inner hooks.
2. Place the XIAO on the rails and slide it toward the USB opening. The opposite bay holds the cell. For USB only, leave out the battery and slider. Install the deck feet down, narrow tongue toward USB. See the [power view](https://m1xxos.github.io/tapich/?power=1) with USB on the right, looking down through the hidden PCB. Route BAT− toward the slider wall then left to the cell. Route BAT+ right then toward the slider, up through the right deck notch. Bring cell positive through the left notch. Keep wires clear of posts and hooks. The 3.2 mm pocket was checked with 2 mm solder envelopes and 1 mm insulated leads. No dedicated JST socket space is provided. Fit the slider through the side opening on the deck shelf. Connect the cell last after checking polarity.
3. Leave slack in the MX leads. Check for pinched wires and pressure on the cell. Hold the rear of the lid up at [about 24°](https://m1xxos.github.io/tapich/?open=1), engage both fixed hooks in the blind pockets toward the slider and lower the rear edge until both catches click.
4. Disconnect power. Press the printed key into both rear windows, lift the edge at the central notch a few millimetres and remove the key. Lift to about 12 mm, slide 1–1.5 mm away from the slider and lift off. Avoid pulling the leads or rotating to 90°. Mechanical fit still needs a physical test.

## Pairing

Tapich advertises automatically on startup and wake. Open Settings → Connectivity → Bluetooth Page Turner and scan for **Tapich**. With USB at the top, press the top key for previous (Up), bottom for next (Down). Learn those actions in CrossPoint if needed. To clear all bonds, hold both keys together for five seconds until the LED stays on. Release both to restart and advertise again. Remove the old reader pairing before scanning again. The LED pulses while waiting and flashes on transmission. After 15 idle minutes either button wakes the remote. Retest both directions after reconnecting.

The [CAD generator](../cad/tapich.py) checks solid validity, component intersections and key travel. Electronics are simplified envelopes. Code is MIT licensed, hardware is CERN-OHL-P-2.0.
