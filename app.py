# -*- coding: utf-8 -*-
"""
Aplicacion web Flask - Sistema de Firma Digital
Guia de Practica N 10 - Seguridad Informatica

Rutas:
  /            -> pagina principal
  /firmar      -> sube un PDF, lo firma y genera QR
  /verificar   -> sube PDF + firma y valida
  /historial   -> lista de documentos firmados
"""
import os
from datetime import datetime, timezone

from flask import (Flask, request, render_template, redirect,
                   url_for, flash, send_from_directory)
from werkzeug.utils import secure_filename

import firma_digital as fd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.join(BASE_DIR, "repositorio")
TMP_DIR = os.path.join(BASE_DIR, "tmp")
os.makedirs(REPO_DIR, exist_ok=True)
os.makedirs(TMP_DIR, exist_ok=True)

app = Flask(__name__)
app.secret_key = "practica10-firma-digital"


def _hay_ca():
    return os.path.exists(fd.CLAVE_PRIVADA) and os.path.exists(fd.CERTIFICADO)


@app.route("/")
def index():
    return render_template("index.html", ca_ok=_hay_ca())


@app.route("/firmar", methods=["POST"])
def firmar():
    if not _hay_ca():
        flash("No se encontro la CA. Ejecuta primero generar_ca (ver README).", "error")
        return redirect(url_for("index"))

    archivo = request.files.get("documento")
    if not archivo or archivo.filename == "":
        flash("Selecciona un documento para firmar.", "error")
        return redirect(url_for("index"))

    nombre = secure_filename(archivo.filename)
    ruta_pdf = os.path.join(REPO_DIR, nombre)
    archivo.save(ruta_pdf)

    hash_hex, ruta_firma = fd.firmar_documento(ruta_pdf)
    id_doc = "CERT-" + datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    fecha = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    fd.generar_qr(id_doc, fecha, hash_hex)
    fd.registrar_en_historial(id_doc, ruta_pdf, hash_hex)

    return render_template("resultado.html",
                           titulo="Documento firmado",
                           exito=True,
                           datos={
                               "ID": id_doc,
                               "Archivo": nombre,
                               "Hash SHA-256": hash_hex,
                               "Firma": os.path.basename(ruta_firma),
                           },
                           qr=f"qr_{id_doc}.png",
                           descargas=[
                               ("Descargar firma (.sig)", os.path.basename(ruta_firma)),
                               ("Descargar PDF", nombre),
                           ])


@app.route("/verificar", methods=["POST"])
def verificar():
    pdf = request.files.get("documento")
    firma = request.files.get("firma")
    if not pdf or not firma or pdf.filename == "" or firma.filename == "":
        flash("Debes subir el documento Y su archivo de firma (.sig).", "error")
        return redirect(url_for("index"))

    ruta_pdf = os.path.join(TMP_DIR, secure_filename(pdf.filename))
    ruta_sig = os.path.join(TMP_DIR, secure_filename(firma.filename))
    pdf.save(ruta_pdf)
    firma.save(ruta_sig)

    valido = fd.verificar_documento(ruta_pdf, ruta_sig)
    with open(ruta_pdf, "rb") as f:
        hash_hex = fd.sha256_hex(f.read())

    return render_template("resultado.html",
                           titulo="Resultado de la verificacion",
                           exito=valido,
                           verificacion=True,
                           datos={
                               "Documento": pdf.filename,
                               "Hash calculado": hash_hex,
                               "Estado": "FIRMA VALIDA" if valido else "FIRMA INVALIDA",
                           })


@app.route("/historial")
def historial():
    return render_template("historial.html", registros=fd.consultar_historial())


@app.route("/repositorio/<path:nombre>")
def repo_file(nombre):
    # Sirve archivos en linea (usado para mostrar el QR en el navegador).
    return send_from_directory(REPO_DIR, nombre)


@app.route("/descargar/<path:nombre>")
def descargar(nombre):
    # Fuerza la descarga del archivo (la firma .sig o el PDF firmado).
    return send_from_directory(REPO_DIR, nombre, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
