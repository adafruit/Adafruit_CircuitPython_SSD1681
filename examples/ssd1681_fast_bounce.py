# SPDX-FileCopyrightText: 2026 Mikey Sklar for Adafruit Industries
#
# SPDX-License-Identifier: Unlicense

"""Bounce a ball on the 1.54" 200x200 monochrome display with fast updates.

Needs CircuitPython with fast e-paper support. Wiring for a Feather and the EYESPI breakout:
TCS to D9, DC to D10, RST to D11, BUSY to D12. The Feather RP2040 ThinkInk uses its 24-pin
connector instead.

Fast updates exceed panel makers' refresh limits, and long-term wear on the panel is unknown.
"""

import time

import board
import busio
import displayio
import vectorio
from fourwire import FourWire

import adafruit_ssd1681

if "EPD_MOSI" in dir(board):  # Feather RP2040 ThinkInk
    spi = busio.SPI(board.EPD_SCK, MOSI=board.EPD_MOSI, MISO=None)
    epd_cs = board.EPD_CS
    epd_dc = board.EPD_DC
    epd_reset = board.EPD_RESET
    epd_busy = board.EPD_BUSY
else:
    spi = board.SPI()  # Uses SCK and MOSI
    epd_cs = board.D9
    epd_dc = board.D10
    epd_reset = board.D11
    epd_busy = board.D12

display_bus = FourWire(
    spi, command=epd_dc, chip_select=epd_cs, reset=epd_reset, baudrate=20_000_000
)

# lag_frames turns on fast updates. Each change is driven for 16 refreshes: more gives darker
# motion with more smear and uses more memory (5000 bytes per frame).
display = adafruit_ssd1681.SSD1681(
    display_bus, width=200, height=200, busy_pin=epd_busy, lag_frames=16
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
