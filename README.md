[English](README.en.md) · **Español**

<p align="center"><img src="assets/cabecera.svg" alt="Rejilla de bits donde cambia el último de cada byte" width="100%"></p>

# Esteganografía LSB

Esconde un texto dentro de una imagen cambiando solo el último bit de cada color, y mide cuánto cuesta encontrarlo. Trabajo de Criptografía (UAX).

**Autora:** Amaia Martín Grande

**[Abrir la demo en el navegador](https://amg00005.github.io/lsb-steganography/)**

[![Vista previa de la demo](assets/demo.png)](https://amg00005.github.io/lsb-steganography/)

## Cómo funciona

Cada píxel tiene tres números de 0 a 255 (rojo, verde y azul). El mensaje se pasa a binario y cada bit sustituye al último bit de uno de esos números. El color cambia como mucho en 1, así que no se nota a simple vista. Una marca de 16 bits señala el final.

## Qué hay aquí

- `lsb_steganography.py`: menú para esconder, leer y comparar imágenes.
- `deteccion_lsb.ipynb`: genera 100 imágenes de ruido, esconde un mensaje en una y la busca de dos formas.

## Resultado

Buscar solo la cabecera del mensaje lee unas 75.000 veces menos bits que revisar cada imagen entera. En la práctica fue unas 4 veces más rápido con imágenes de 1000 × 1000, porque casi todo el tiempo se va en abrir los PNG.

## Cómo ejecutarlo

```bash
pip install pillow numpy pandas matplotlib jupyter
python lsb_steganography.py
```

Guarda siempre el resultado en PNG. El JPG modifica los bits y borra el mensaje.
