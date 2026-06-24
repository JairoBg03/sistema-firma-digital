# -*- coding: utf-8 -*-
"""
Sistema de Firma Digital de Documentos Electronicos
Guia de Practica N 10 - Seguridad Informatica

Modulo nucleo: firmar, verificar, hash SHA-256 y generacion de QR.
Usa RSA-2048 con esquema de relleno PSS y hash SHA-256.
"""
import os
import json
import hashlib
from datetime import datetime, timezone

import qrcode
from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

# --- Rutas base ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CLAVE_PRIVADA = os.path.join(BASE_DIR, "universidad.key")
CERTIFICADO = os.path.join(BASE_DIR, "universidad.crt")
REPO_DIR = os.path.join(BASE_DIR, "repositorio")
HISTORIAL = os.path.join(REPO_DIR, "historial.json")

# Esquema de firma: RSA-PSS + SHA-256 (recomendado actualmente)
PSS = padding.PSS(
    mgf=padding.MGF1(hashes.SHA256()),
    salt_length=padding.PSS.MAX_LENGTH,
)


# ---------------------------------------------------------------------------
# Utilidades de hash y claves
# ---------------------------------------------------------------------------
def sha256_hex(data: bytes) -> str:
    """Devuelve el hash SHA-256 en hexadecimal (64 caracteres)."""
    return hashlib.sha256(data).hexdigest()


def cargar_clave_privada(ruta: str = CLAVE_PRIVADA):
    with open(ruta, "rb") as f:
        return serialization.load_pem_private_key(f.read(), password=None)


def cargar_clave_publica(ruta_cert: str = CERTIFICADO):
    """Extrae la clave publica desde el certificado X.509 de la CA."""
    with open(ruta_cert, "rb") as f:
        cert = x509.load_pem_x509_certificate(f.read())
    return cert.public_key()


# ---------------------------------------------------------------------------
# Modulo 1: Firmar
# ---------------------------------------------------------------------------
def firmar_documento(ruta_pdf: str, ruta_clave: str = CLAVE_PRIVADA):
    """
    1) Lee el documento. 2) Genera el hash SHA-256.
    3) Firma con la clave privada. Guarda la firma como <archivo>.sig.
    Devuelve (hash_hex, ruta_firma).
    """
    with open(ruta_pdf, "rb") as f:
        data = f.read()

    hash_hex = sha256_hex(data)
    private_key = cargar_clave_privada(ruta_clave)
    firma = private_key.sign(data, PSS, hashes.SHA256())

    ruta_firma = ruta_pdf + ".sig"
    with open(ruta_firma, "wb") as f:
        f.write(firma)
    return hash_hex, ruta_firma


# ---------------------------------------------------------------------------
# Modulo 2: Verificar
# ---------------------------------------------------------------------------
def verificar_documento(ruta_pdf: str, ruta_firma: str,
                        ruta_cert: str = CERTIFICADO) -> bool:
    """
    1) Lee el PDF y la firma. 2) Recalcula el hash (implicito en verify).
    3) Verifica la firma con la clave publica. True = valida, False = invalida.
    """
    with open(ruta_pdf, "rb") as f:
        data = f.read()
    with open(ruta_firma, "rb") as f:
        firma = f.read()

    public_key = cargar_clave_publica(ruta_cert)
    try:
        public_key.verify(firma, data, PSS, hashes.SHA256())
        return True
    except InvalidSignature:
        return False


# ---------------------------------------------------------------------------
# Modulo 3: Codigo QR de verificacion publica
# ---------------------------------------------------------------------------
def generar_qr(id_doc: str, fecha: str, hash_doc: str,
               url_base: str = "https://firma.uns.edu.pe",
               carpeta: str = REPO_DIR) -> str:
    """Genera un QR con ID, fecha, hash y URL de verificacion."""
    contenido = (
        f"ID:{id_doc}|FECHA:{fecha}|HASH:{hash_doc}|"
        f"URL:{url_base}/verificar?id={id_doc}"
    )
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,
                       box_size=10, border=2)
    qr.add_data(contenido)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1F4E79", back_color="white")
    ruta_qr = os.path.join(carpeta, f"qr_{id_doc}.png")
    img.save(ruta_qr)
    return ruta_qr


# ---------------------------------------------------------------------------
# Historial (caso de uso: consultar historial)
# ---------------------------------------------------------------------------
def _leer_historial() -> list:
    if os.path.exists(HISTORIAL):
        with open(HISTORIAL, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def registrar_en_historial(id_doc: str, archivo: str, hash_doc: str) -> dict:
    historial = _leer_historial()
    registro = {
        "id": id_doc,
        "archivo": os.path.basename(archivo),
        "hash": hash_doc,
        "fecha": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    }
    historial.append(registro)
    os.makedirs(REPO_DIR, exist_ok=True)
    with open(HISTORIAL, "w", encoding="utf-8") as f:
        json.dump(historial, f, indent=2, ensure_ascii=False)
    return registro


def consultar_historial() -> list:
    return _leer_historial()


# ---------------------------------------------------------------------------
# Prueba rapida por linea de comandos
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    pdf = os.path.join(BASE_DIR, "ejemplos", "certificado_ejemplo.pdf")
    print("== Firmando:", pdf)
    h, sig = firmar_documento(pdf)
    print("   Hash SHA-256:", h)
    print("   Firma guardada en:", sig)

    print("== Verificando documento integro...")
    ok = verificar_documento(pdf, sig)
    print("   Resultado:", "FIRMA VALIDA" if ok else "FIRMA INVALIDA")

    id_doc = "CERT-2026-000123"
    fecha = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    qr = generar_qr(id_doc, fecha, h)
    registrar_en_historial(id_doc, pdf, h)
    print("== QR generado en:", qr)
    print("== Historial:", consultar_historial())
