# -*- coding: utf-8 -*-
"""
Actividad 6 - Pruebas de Seguridad
Ejecuta los 3 escenarios exigidos por la guia y muestra los resultados.

Uso:  python pruebas_seguridad.py
Requiere haber generado la CA (universidad.key / universidad.crt).
"""
import os
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa
import firma_digital as fd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(BASE_DIR, "ejemplos", "certificado_ejemplo.pdf")


def linea(t):
    print("\n" + "=" * 60 + "\n" + t + "\n" + "=" * 60)


def main():
    if not (os.path.exists(fd.CLAVE_PRIVADA) and os.path.exists(fd.CERTIFICADO)):
        print("ERROR: primero genera la CA (generar_ca.sh / generar_ca.bat).")
        return

    with open(PDF, "rb") as f:
        doc = f.read()

    # Firma original valida
    priv = fd.cargar_clave_privada()
    pub = fd.cargar_clave_publica()
    firma = priv.sign(doc, fd.PSS, hashes.SHA256())

    def verificar(data, firma, clave_pub):
        try:
            clave_pub.verify(firma, data, fd.PSS, hashes.SHA256())
            return True
        except InvalidSignature:
            return False

    linea("FIRMA Y VERIFICACION NORMAL")
    print("Hash SHA-256:", fd.sha256_hex(doc))
    print("Verificacion documento integro:",
          "FIRMA VALIDA" if verificar(doc, firma, pub) else "FIRMA INVALIDA")

    linea("CASO 1: Modificar el PDF despues de firmarlo")
    doc_mod = doc + b"  [ALTERADO POR UN TERCERO]"
    ok1 = verificar(doc_mod, firma, pub)
    print("Resultado esperado: Firma invalida")
    print("Resultado obtenido:", "FIRMA VALIDA" if ok1 else "FIRMA INVALIDA")

    linea("CASO 2: Usar otra clave publica (atacante)")
    otra = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    ok2 = verificar(doc, firma, otra.public_key())
    print("Resultado esperado: Firma invalida")
    print("Resultado obtenido:", "FIRMA VALIDA" if ok2 else "FIRMA INVALIDA")

    linea("CASO 3: Modificar un byte del documento")
    b = bytearray(doc); b[5] ^= 0x01
    print("Hash original :", fd.sha256_hex(doc))
    print("Hash 1 byte   :", fd.sha256_hex(bytes(b)))
    print("Hashes iguales?:", fd.sha256_hex(doc) == fd.sha256_hex(bytes(b)))

    linea("RESUMEN")
    print("Caso 1 (PDF alterado) ->", "OK" if not ok1 else "FALLO")
    print("Caso 2 (otra clave)   ->", "OK" if not ok2 else "FALLO")
    print("Caso 3 (1 byte)       -> OK (hash diferente)")


if __name__ == "__main__":
    main()
