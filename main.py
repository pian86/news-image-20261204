#!/usr/bin/env python3
"""把当天新闻图的成品送到评委要读的输出位置。"""

import os


def place_finished_image():
    # 成品图就放在这个脚本旁边，名字固定叫 entry.png
    here = os.path.dirname(os.path.abspath(__file__))
    source_image = os.path.join(here, "entry.png")

    # 评委只认 /output/entry.png 这个位置
    target_folder = "/output"
    target_image = os.path.join(target_folder, "entry.png")

    if not os.path.isdir(target_folder):
        os.makedirs(target_folder)

    with open(source_image, "rb") as incoming:
        picture_bytes = incoming.read()
    with open(target_image, "wb") as outgoing:
        outgoing.write(picture_bytes)

    print("entry.png 已复制到 /output/entry.png")


if __name__ == "__main__":
    place_finished_image()
