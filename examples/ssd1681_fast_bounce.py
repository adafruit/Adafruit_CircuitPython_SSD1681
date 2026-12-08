# SPDX-FileCopyrightText: 2026 Mikey Sklar for Adafruit Industries
#
# SPDX-License-Identifier: Unlicense

"""Bounce a ball on the 1.54" 200x200 monochrome display with fast updates.

Needs CircuitPython with fast e-paper support. Wiring for a Feather and the EYESPI breakout:
TCS to D9, DC to D10, RST to D11, BUSY to D12.

Fast updates exceed panel makers' refresh limits, and long-term wear on the panel is unknown.
"""

import time

import board
import displayio
import vectorio
from fourwire import FourWire

import adafruit_ssd1681

displayio.release_displays()

spi = board.SPI()
display_bus = FourWire(
    spi, command=board.D10, chip_select=board.D9, reset=board.D11, baudrate=20_000_000
)

# lag_frames turns on fast updates. Each change is driven for 16 refreshes: more gives darker
# motion with more smear and uses more memory (5000 bytes per frame).
display = adafruit_ssd1681.SSD1681(
    display_bus, width=200, height=200, busy_pin=board.D12, lag_frames=16
)

palette = displayio.Palette(2)
palette[0] = 0xFFFFFF
palette[1] = 0x000000
root = displayio.Group()
root.append(vectorio.Rectangle(pixel_shader=palette, width=200, height=200, x=0, y=0))
ball = vectorio.Circle(pixel_shader=palette, radius=16, x=40, y=60, color_index=1)
root.append(ball)
display.root_group = root

dx, dy = 3, 2
last_clean = time.monotonic()
while True:
    # A gray trail builds up along the path. clean() wipes the panel back to white.
    if time.monotonic() - last_clean > 30:
        display.clean()
        last_clean = time.monotonic()
    if not display.busy:
        ball.x += dx
        ball.y += dy
        if not 16 <= ball.x <= 184:
            dx = -dx
        if not 16 <= ball.y <= 184:
            dy = -dy
        display.refresh()
