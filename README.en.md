**English** · [Español](README.md)

<p align="center"><img src="assets/header.svg" alt="A grid of bits where only the last one of each byte changes" width="100%"></p>

# LSB steganography

Hides text inside an image by changing only the last bit of each colour, and measures how hard it is to find. Cryptography coursework (UAX).

**Author:** Amaia Martín Grande

**[Open the live demo](https://amg00005.github.io/lsb-steganography/en.html)**

[![Demo preview](assets/demo.en.png)](https://amg00005.github.io/lsb-steganography/en.html)

## How it works

Each pixel holds three numbers from 0 to 255 (red, green and blue). The message is turned into binary, and each bit replaces the last bit of one of those numbers. A colour changes by 1 at most, so the eye does not notice. A 16-bit mark signals the end.

## What is here

- `lsb_steganography.py`: a menu to hide, read and compare images (in Spanish).
- `deteccion_lsb.ipynb`: creates 100 noise images, hides a message in one and looks for it in two ways.

## Result

Looking only for the message header reads about 75,000 times fewer bits than checking each whole image. In practice it was about 4 times faster on 1000 × 1000 images, because most of the time goes into opening the PNG files.

## How to run it

```bash
pip install pillow numpy pandas matplotlib jupyter
python lsb_steganography.py
```

Always save the result as PNG. JPG changes the bits and destroys the message.
