#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
    ESTEGANOGRAFÍA LSB (LEAST SIGNIFICANT BIT) EN IMÁGENES
================================================================================

    Universidad Alfonso X el Sabio
    Asignatura: Criptografía
    Tema 2: Conceptos Básicos - Esteganografía

    Autor: Jorge Calvo
    Fecha: 2026

================================================================================
    TEORÍA: ¿QUÉ ES LA ESTEGANOGRAFÍA?
================================================================================

    La ESTEGANOGRAFÍA es el arte de ocultar información dentro de otro medio
    aparentemente inocente. A diferencia de la criptografía (que hace el mensaje
    ilegible), la esteganografía OCULTA que existe un mensaje.

    DIFERENCIA CLAVE:
    -----------------
    - Criptografía: "Xh#k@!" → Todos saben que hay un secreto, pero no pueden leerlo
    - Esteganografía: "Foto de gatito" → Nadie sabe que hay un secreto oculto

    MÉTODO LSB (Least Significant Bit):
    ------------------------------------
    Las imágenes digitales están formadas por píxeles. Cada píxel tiene 3 colores:
    - Rojo (R): valor de 0 a 255
    - Verde (G): valor de 0 a 255
    - Azul (B): valor de 0 a 255

    Cada valor de color se representa con 8 bits. Por ejemplo:
        157 = 10011101 (en binario)

    El BIT MENOS SIGNIFICATIVO (LSB) es el último bit (el de la derecha).
    Si cambiamos solo ese bit, el color cambia mínimamente:
        157 = 10011101 (original)
        156 = 10011100 (cambiando el último bit)

    ¡El ojo humano NO puede distinguir la diferencia entre 157 y 156!

    Por tanto, podemos usar ese último bit para ocultar información.

================================================================================
    CAPACIDAD DE OCULTACIÓN
================================================================================

    Cada píxel tiene 3 colores (RGB) = podemos ocultar 3 bits por píxel

    Fórmula: Capacidad = (Ancho × Alto × 3) / 8 bytes

    Ejemplo para imagen Full HD (1920 × 1080):
        Capacidad = (1920 × 1080 × 3) / 8 = 777,600 bytes ≈ 760 KB

    ¡Podemos ocultar un documento completo en una simple foto!

================================================================================
"""

from PIL import Image
import os

# ==============================================================================
#                           CONSTANTES Y CONFIGURACIÓN
# ==============================================================================

# Delimitador para marcar el fin del mensaje oculto
# Usamos una secuencia que es muy improbable que aparezca en texto normal
DELIMITADOR = "<<<FIN>>>"


# ==============================================================================
#                    FUNCIONES DE CONVERSIÓN BINARIA
# ==============================================================================

def texto_a_binario(texto):
    """
    Convierte un texto a su representación binaria.

    Cada carácter se convierte a su código ASCII y luego a binario de 8 bits.

    Ejemplo:
        'H' → 72 → '01001000'
        'i' → 105 → '01101001'
        'Hi' → '0100100001101001'

    Args:
        texto (str): Texto a convertir

    Returns:
        str: Cadena de bits ('0' y '1')
    """
    binario = ""
    for caracter in texto:
        # ord() devuelve el código ASCII del carácter
        codigo_ascii = ord(caracter)
        # format() convierte a binario con 8 dígitos (rellena con ceros)
        bits = format(codigo_ascii, '08b')
        binario += bits

    return binario


def binario_a_texto(binario):
    """
    Convierte una cadena binaria de vuelta a texto.

    Toma grupos de 8 bits y los convierte al carácter correspondiente.

    Ejemplo:
        '0100100001101001' → 'Hi'

    Args:
        binario (str): Cadena de bits

    Returns:
        str: Texto recuperado
    """
    texto = ""

    # Procesar de 8 en 8 bits
    for i in range(0, len(binario), 8):
        byte = binario[i:i+8]
        if len(byte) == 8:
            # int() con base 2 convierte binario a decimal
            codigo_ascii = int(byte, 2)
            # chr() convierte código ASCII a carácter
            caracter = chr(codigo_ascii)
            texto += caracter

    return texto


# ==============================================================================
#                    FUNCIONES DE MANIPULACIÓN DE BITS
# ==============================================================================

def modificar_lsb(valor, bit):
    """
    Modifica el bit menos significativo (LSB) de un valor.

    TEORÍA:
    -------
    El LSB es el bit de la posición 0 (el más a la derecha).
    Para modificarlo, usamos operaciones a nivel de bits:

    - valor & 254: Pone el último bit a 0 (254 = 11111110 en binario)
    - | int(bit): Establece el último bit al valor deseado

    Ejemplo:
        valor = 157 = 10011101
        bit = '0'
        157 & 254 = 10011100 = 156
        156 | 0 = 156

    Args:
        valor (int): Valor del color (0-255)
        bit (str): Bit a insertar ('0' o '1')

    Returns:
        int: Valor modificado
    """
    # Paso 1: Limpiar el último bit (ponerlo a 0)
    valor_limpio = valor & 254  # 254 = 11111110

    # Paso 2: Establecer el nuevo bit
    nuevo_valor = valor_limpio | int(bit)

    return nuevo_valor


def obtener_lsb(valor):
    """
    Obtiene el bit menos significativo (LSB) de un valor.

    TEORÍA:
    -------
    Usamos la operación AND con 1 (00000001) para extraer solo el último bit.

    Ejemplo:
        valor = 157 = 10011101
        157 & 1 = 00000001 & 10011101 = 1

    Args:
        valor (int): Valor del color (0-255)

    Returns:
        str: El LSB como cadena ('0' o '1')
    """
    lsb = valor & 1  # 1 = 00000001
    return str(lsb)


# ==============================================================================
#                    FUNCIÓN PRINCIPAL: OCULTAR MENSAJE
# ==============================================================================

def ocultar_mensaje(ruta_imagen, mensaje, ruta_salida, verbose=True):
    """
    Oculta un mensaje dentro de una imagen usando el método LSB.

    ALGORITMO:
    ----------
    1. Cargar la imagen y obtener sus píxeles
    2. Añadir delimitador al mensaje para saber dónde termina
    3. Convertir el mensaje a binario
    4. Verificar que el mensaje cabe en la imagen
    5. Para cada bit del mensaje:
       - Tomar un valor de color de un píxel
       - Modificar su LSB con el bit del mensaje
       - Guardar el píxel modificado
    6. Guardar la imagen modificada

    Args:
        ruta_imagen (str): Ruta a la imagen original (PNG o BMP recomendado)
        mensaje (str): Mensaje a ocultar
        ruta_salida (str): Ruta donde guardar la imagen con el mensaje
        verbose (bool): Si True, muestra información del proceso

    Returns:
        bool: True si se ocultó correctamente, False si hubo error
    """
    if verbose:
        print("\n" + "="*70)
        print("         ESTEGANOGRAFÍA LSB: OCULTAR MENSAJE")
        print("="*70)

    # Paso 1: Cargar la imagen
    try:
        imagen = Image.open(ruta_imagen)
        if verbose:
            print(f"\n  ✓ Imagen cargada: {ruta_imagen}")
            print(f"    Tamaño: {imagen.width} × {imagen.height} píxeles")
            print(f"    Modo: {imagen.mode}")
    except FileNotFoundError:
        print(f"\n  ✗ Error: No se encontró la imagen '{ruta_imagen}'")
        return False

    # Convertir a RGB si es necesario (por si tiene canal alfa o es escala de grises)
    if imagen.mode != 'RGB':
        imagen = imagen.convert('RGB')
        if verbose:
            print(f"    Convertida a modo RGB")

    # Paso 2: Preparar el mensaje con delimitador
    mensaje_completo = mensaje + DELIMITADOR
    if verbose:
        print(f"\n  Mensaje original: '{mensaje}'")
        print(f"  Con delimitador: '{mensaje_completo}'")

    # Paso 3: Convertir mensaje a binario
    mensaje_binario = texto_a_binario(mensaje_completo)
    num_bits = len(mensaje_binario)

    if verbose:
        print(f"\n  Mensaje en binario ({num_bits} bits):")
        # Mostrar primeros 64 bits como ejemplo
        muestra = mensaje_binario[:64] + "..." if len(mensaje_binario) > 64 else mensaje_binario
        print(f"    {muestra}")

    # Paso 4: Verificar capacidad
    capacidad_bits = imagen.width * imagen.height * 3
    capacidad_bytes = capacidad_bits // 8

    if verbose:
        print(f"\n  Capacidad de la imagen:")
        print(f"    {capacidad_bits:,} bits = {capacidad_bytes:,} bytes")
        print(f"  Tamaño del mensaje: {num_bits} bits = {num_bits // 8} bytes")

    if num_bits > capacidad_bits:
        print(f"\n  ✗ Error: El mensaje es demasiado grande para esta imagen!")
        print(f"    Necesitas una imagen más grande o un mensaje más corto.")
        return False

    porcentaje = (num_bits / capacidad_bits) * 100
    if verbose:
        print(f"  Uso de capacidad: {porcentaje:.2f}%")

    # Paso 5: Obtener los píxeles de la imagen
    pixeles = list(imagen.getdata())

    if verbose:
        print(f"\n  Ocultando mensaje en los píxeles...")
        print(f"  " + "-"*50)

    # Paso 6: Modificar los píxeles
    indice_bit = 0
    pixeles_modificados = []

    for i, pixel in enumerate(pixeles):
        r, g, b = pixel

        # Modificar R si hay bits pendientes
        if indice_bit < num_bits:
            r = modificar_lsb(r, mensaje_binario[indice_bit])
            indice_bit += 1

        # Modificar G si hay bits pendientes
        if indice_bit < num_bits:
            g = modificar_lsb(g, mensaje_binario[indice_bit])
            indice_bit += 1

        # Modificar B si hay bits pendientes
        if indice_bit < num_bits:
            b = modificar_lsb(b, mensaje_binario[indice_bit])
            indice_bit += 1

        pixeles_modificados.append((r, g, b))

        # Mostrar progreso para los primeros píxeles
        if verbose and i < 3 and indice_bit <= num_bits:
            print(f"\n  Píxel {i}:")
            print(f"    Original: RGB({pixel[0]}, {pixel[1]}, {pixel[2]})")
            print(f"    Modificado: RGB({r}, {g}, {b})")

    if verbose:
        print(f"\n  ..." )
        print(f"  (modificados {min(len(pixeles_modificados), (num_bits + 2) // 3)} píxeles)")

    # Paso 7: Crear nueva imagen con los píxeles modificados
    imagen_stego = Image.new('RGB', imagen.size)
    imagen_stego.putdata(pixeles_modificados)

    # Paso 8: Guardar la imagen
    # IMPORTANTE: Usar PNG o BMP (sin compresión con pérdida)
    # JPEG destruiría los bits LSB
    if not ruta_salida.lower().endswith(('.png', '.bmp')):
        ruta_salida = ruta_salida + '.png'
        if verbose:
            print(f"\n  ⚠ Cambiando formato a PNG (JPEG destruiría el mensaje)")

    imagen_stego.save(ruta_salida)

    if verbose:
        print(f"\n  ✓ Imagen guardada: {ruta_salida}")
        print("\n" + "="*70)
        print("  ¡MENSAJE OCULTADO EXITOSAMENTE!")
        print("="*70)

    return True


# ==============================================================================
#                    FUNCIÓN PRINCIPAL: EXTRAER MENSAJE
# ==============================================================================

def extraer_mensaje(ruta_imagen, verbose=True):
    """
    Extrae un mensaje oculto de una imagen usando el método LSB.

    ALGORITMO:
    ----------
    1. Cargar la imagen
    2. Para cada píxel, extraer el LSB de cada color (R, G, B)
    3. Juntar todos los bits extraídos
    4. Convertir grupos de 8 bits a caracteres
    5. Buscar el delimitador para saber dónde termina el mensaje

    Args:
        ruta_imagen (str): Ruta a la imagen con mensaje oculto
        verbose (bool): Si True, muestra información del proceso

    Returns:
        str: El mensaje extraído, o None si hubo error
    """
    if verbose:
        print("\n" + "="*70)
        print("         ESTEGANOGRAFÍA LSB: EXTRAER MENSAJE")
        print("="*70)

    # Paso 1: Cargar la imagen
    try:
        imagen = Image.open(ruta_imagen)
        if verbose:
            print(f"\n  ✓ Imagen cargada: {ruta_imagen}")
            print(f"    Tamaño: {imagen.width} × {imagen.height} píxeles")
    except FileNotFoundError:
        print(f"\n  ✗ Error: No se encontró la imagen '{ruta_imagen}'")
        return None

    # Convertir a RGB si es necesario
    if imagen.mode != 'RGB':
        imagen = imagen.convert('RGB')

    # Paso 2: Obtener los píxeles
    pixeles = list(imagen.getdata())

    if verbose:
        print(f"\n  Extrayendo bits LSB de los píxeles...")
        print(f"  " + "-"*50)

    # Paso 3: Extraer todos los bits LSB
    bits_extraidos = ""

    for i, pixel in enumerate(pixeles):
        r, g, b = pixel

        # Extraer LSB de cada color
        bits_extraidos += obtener_lsb(r)
        bits_extraidos += obtener_lsb(g)
        bits_extraidos += obtener_lsb(b)

        # Mostrar primeros píxeles como ejemplo
        if verbose and i < 3:
            print(f"\n  Píxel {i}: RGB({r}, {g}, {b})")
            print(f"    LSBs extraídos: {obtener_lsb(r)}{obtener_lsb(g)}{obtener_lsb(b)}")

        # Optimización: revisar periódicamente si hemos encontrado el delimitador
        if len(bits_extraidos) % 800 == 0:  # Cada 100 caracteres aprox
            texto_parcial = binario_a_texto(bits_extraidos)
            if DELIMITADOR in texto_parcial:
                break

    if verbose:
        print(f"\n  ...")
        print(f"  Total bits extraídos: {len(bits_extraidos)}")

    # Paso 4: Convertir bits a texto
    texto_completo = binario_a_texto(bits_extraidos)

    # Paso 5: Buscar el delimitador
    if DELIMITADOR in texto_completo:
        mensaje = texto_completo.split(DELIMITADOR)[0]

        if verbose:
            print(f"\n  ✓ Delimitador encontrado")
            print(f"\n" + "="*70)
            print("  MENSAJE EXTRAÍDO:")
            print("="*70)
            print(f"\n  \"{mensaje}\"")
            print("\n" + "="*70)

        return mensaje
    else:
        if verbose:
            print(f"\n  ⚠ No se encontró delimitador")
            print(f"    Es posible que la imagen no contenga mensaje oculto")
            print(f"    o que el mensaje esté corrupto")

        return None


# ==============================================================================
#                    FUNCIONES DE DEMOSTRACIÓN
# ==============================================================================

def demostrar_conversion_binaria():
    """
    Demuestra cómo funciona la conversión de texto a binario.
    """
    print("\n" + "="*70)
    print("    DEMOSTRACIÓN: CONVERSIÓN TEXTO ↔ BINARIO")
    print("="*70)

    texto = "Hola"

    print(f"\n  Texto original: '{texto}'")
    print(f"\n  Conversión carácter por carácter:")
    print(f"  " + "-"*50)

    for caracter in texto:
        codigo = ord(caracter)
        binario = format(codigo, '08b')
        print(f"    '{caracter}' → ASCII {codigo:3d} → {binario}")

    binario_completo = texto_a_binario(texto)
    print(f"\n  Binario completo: {binario_completo}")

    texto_recuperado = binario_a_texto(binario_completo)
    print(f"  Texto recuperado: '{texto_recuperado}'")

    print(f"\n  ✓ Verificación: {'Correcto!' if texto == texto_recuperado else 'Error!'}")


def demostrar_modificacion_lsb():
    """
    Demuestra cómo funciona la modificación del LSB.
    """
    print("\n" + "="*70)
    print("    DEMOSTRACIÓN: MODIFICACIÓN DEL LSB")
    print("="*70)

    valor_original = 157

    print(f"\n  Valor original: {valor_original}")
    print(f"  En binario: {format(valor_original, '08b')}")
    print(f"  " + "-"*40)

    # Modificar LSB a 0
    valor_con_0 = modificar_lsb(valor_original, '0')
    print(f"\n  Insertando bit '0':")
    print(f"    {format(valor_original, '08b')} → {format(valor_con_0, '08b')}")
    print(f"    Valor: {valor_original} → {valor_con_0}")
    print(f"    Diferencia: {abs(valor_original - valor_con_0)}")

    # Modificar LSB a 1
    valor_con_1 = modificar_lsb(valor_original, '1')
    print(f"\n  Insertando bit '1':")
    print(f"    {format(valor_original, '08b')} → {format(valor_con_1, '08b')}")
    print(f"    Valor: {valor_original} → {valor_con_1}")
    print(f"    Diferencia: {abs(valor_original - valor_con_1)}")

    print(f"\n  Conclusión:")
    print(f"    El cambio máximo es de 1 unidad (de 0-255)")
    print(f"    ¡El ojo humano NO puede distinguir esta diferencia!")


def crear_imagen_prueba(ruta="imagen_prueba.png", ancho=100, alto=100):
    """
    Crea una imagen de prueba con un gradiente de colores.

    Args:
        ruta (str): Ruta donde guardar la imagen
        ancho (int): Ancho en píxeles
        alto (int): Alto en píxeles

    Returns:
        str: Ruta de la imagen creada
    """
    print(f"\n  Creando imagen de prueba ({ancho}×{alto})...")

    imagen = Image.new('RGB', (ancho, alto))
    pixeles = []

    for y in range(alto):
        for x in range(ancho):
            # Crear un gradiente colorido
            r = int((x / ancho) * 255)
            g = int((y / alto) * 255)
            b = int(((x + y) / (ancho + alto)) * 255)
            pixeles.append((r, g, b))

    imagen.putdata(pixeles)
    imagen.save(ruta)

    print(f"  ✓ Imagen guardada: {ruta}")
    return ruta


def comparar_imagenes(ruta1, ruta2):
    """
    Compara dos imágenes y muestra las diferencias.

    Args:
        ruta1 (str): Ruta a la primera imagen
        ruta2 (str): Ruta a la segunda imagen
    """
    print("\n" + "="*70)
    print("    COMPARACIÓN DE IMÁGENES")
    print("="*70)

    try:
        img1 = Image.open(ruta1)
        img2 = Image.open(ruta2)
    except FileNotFoundError as e:
        print(f"\n  ✗ Error: {e}")
        return

    if img1.size != img2.size:
        print(f"\n  ✗ Las imágenes tienen tamaños diferentes")
        return

    pixeles1 = list(img1.getdata())
    pixeles2 = list(img2.getdata())

    diferencias = 0
    max_diferencia = 0

    for p1, p2 in zip(pixeles1, pixeles2):
        for c1, c2 in zip(p1, p2):
            if c1 != c2:
                diferencias += 1
                max_diferencia = max(max_diferencia, abs(c1 - c2))

    total_valores = len(pixeles1) * 3

    print(f"\n  Imagen 1: {ruta1}")
    print(f"  Imagen 2: {ruta2}")
    print(f"\n  Resultados:")
    print(f"    Total valores de color: {total_valores:,}")
    print(f"    Valores modificados: {diferencias:,}")
    print(f"    Porcentaje modificado: {(diferencias/total_valores)*100:.2f}%")
    print(f"    Diferencia máxima por valor: {max_diferencia}")

    if max_diferencia <= 1:
        print(f"\n  ✓ Las diferencias son INVISIBLES al ojo humano")
    else:
        print(f"\n  ⚠ Hay diferencias visibles (esto no debería pasar con LSB)")


# ==============================================================================
#                    FUNCIÓN DE DEMOSTRACIÓN COMPLETA
# ==============================================================================

def demo_completa():
    """
    Ejecuta una demostración completa del sistema de esteganografía LSB.
    """
    print("\n" + "█"*70)
    print("█" + " "*68 + "█")
    print("█         DEMOSTRACIÓN COMPLETA: ESTEGANOGRAFÍA LSB               █")
    print("█" + " "*68 + "█")
    print("█"*70)

    # Demostración de conceptos básicos
    demostrar_conversion_binaria()
    demostrar_modificacion_lsb()

    # Crear imagen de prueba
    print("\n" + "="*70)
    print("    CREANDO IMAGEN DE PRUEBA")
    print("="*70)

    ruta_original = "imagen_original_demo.png"
    ruta_stego = "imagen_stego_demo.png"

    crear_imagen_prueba(ruta_original, 200, 200)

    # Calcular capacidad
    capacidad = (200 * 200 * 3) // 8
    print(f"  Capacidad: {capacidad:,} bytes ({capacidad/1024:.1f} KB)")

    # Ocultar mensaje
    mensaje_secreto = "¡Hola! Este es un mensaje secreto oculto en la imagen usando el método LSB. Nadie puede ver que está aquí... ¿verdad?"

    print(f"\n  Mensaje a ocultar:")
    print(f"  \"{mensaje_secreto}\"")
    print(f"  Longitud: {len(mensaje_secreto)} caracteres")

    input("\n  Presiona ENTER para ocultar el mensaje...")

    exito = ocultar_mensaje(ruta_original, mensaje_secreto, ruta_stego)

    if not exito:
        return

    # Comparar imágenes
    input("\n  Presiona ENTER para comparar las imágenes...")
    comparar_imagenes(ruta_original, ruta_stego)

    # Extraer mensaje
    input("\n  Presiona ENTER para extraer el mensaje...")
    mensaje_extraido = extraer_mensaje(ruta_stego)

    # Verificar
    print("\n" + "="*70)
    print("    VERIFICACIÓN FINAL")
    print("="*70)

    if mensaje_extraido == mensaje_secreto:
        print(f"\n  ✓ ¡ÉXITO! El mensaje se recuperó correctamente.")
        print(f"\n    Original:  \"{mensaje_secreto}\"")
        print(f"    Extraído:  \"{mensaje_extraido}\"")
    else:
        print(f"\n  ✗ Error: El mensaje no coincide")

    print("\n" + "█"*70)
    print("█              DEMOSTRACIÓN COMPLETADA                             █")
    print("█"*70)


# ==============================================================================
#                              EJECUCIÓN PRINCIPAL
# ==============================================================================

if __name__ == "__main__":
    print("\n" + "█"*70)
    print("█                                                                    █")
    print("█         UNIVERSIDAD ALFONSO X EL SABIO                             █")
    print("█         ASIGNATURA: CRIPTOGRAFÍA                                   █")
    print("█         TEMA 2: ESTEGANOGRAFÍA - MÉTODO LSB                        █")
    print("█                                                                    █")
    print("█"*70)

    print("\n  Opciones disponibles:")
    print("  " + "-"*50)
    print("  1. Ver demostración completa")
    print("  2. Ocultar un mensaje en una imagen")
    print("  3. Extraer un mensaje de una imagen")
    print("  4. Salir")

    while True:
        print("\n" + "-"*50)
        opcion = input("  Elige una opción (1-4): ").strip()

        if opcion == '1':
            demo_completa()

        elif opcion == '2':
            print("\n  OCULTAR MENSAJE")
            print("  " + "-"*40)

            ruta_imagen = input("  Ruta de la imagen original: ").strip()
            if not ruta_imagen:
                ruta_imagen = "imagen_original_demo.png"
                print(f"  Usando imagen por defecto: {ruta_imagen}")

            mensaje = input("  Mensaje a ocultar: ").strip()
            if not mensaje:
                mensaje = "Mensaje secreto de prueba"
                print(f"  Usando mensaje por defecto")

            ruta_salida = input("  Ruta para guardar (dejar vacío para automático): ").strip()
            if not ruta_salida:
                base = os.path.splitext(ruta_imagen)[0]
                ruta_salida = base + "_stego.png"
                print(f"  Guardando en: {ruta_salida}")

            ocultar_mensaje(ruta_imagen, mensaje, ruta_salida)

        elif opcion == '3':
            print("\n  EXTRAER MENSAJE")
            print("  " + "-"*40)

            ruta_imagen = input("  Ruta de la imagen con mensaje: ").strip()
            if not ruta_imagen:
                ruta_imagen = "imagen_stego_demo.png"
                print(f"  Usando imagen por defecto: {ruta_imagen}")

            extraer_mensaje(ruta_imagen)

        elif opcion == '4':
            print("\n  ¡Hasta pronto!")
            break

        else:
            print("  Opción no válida. Elige 1, 2, 3 o 4.")
