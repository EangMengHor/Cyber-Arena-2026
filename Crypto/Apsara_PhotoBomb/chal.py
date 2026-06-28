#!/usr/bin/env python3


SHOTS = [
    ('roll_01.enc', 640, 480),
    ('roll_02.enc', 384, 800),
    ('roll_03.enc', 480, 640),
    ('roll_04.enc', 800, 384),
    ('roll_05.enc', 600, 512),
    ('roll_06.enc', 320, 960),
    ('roll_07.enc', 400, 768),
    ('roll_08.enc', 960, 320),
]

RAW_LEN = 921600
BAND_H = 56

KEYS_AND_COUNTER_BLOCKS = "redacted"


def raw_rgb_to_png(raw, width, height, output_path):
    from PIL import Image
    Image.frombytes("RGB", (width, height), raw).save(output_path)
