#!/usr/bin/env bash
# Actividad 3 - Autoridad Certificadora Local (Linux / Mac / Git Bash)
# Genera la clave privada RSA-2048 y el certificado raiz X.509.
set -e

echo "== 1. Generando clave privada RSA-2048 =="
openssl genrsa -out universidad.key 2048

echo "== 2. Creando certificado raiz X.509 (valido 365 dias) =="
MSYS_NO_PATHCONV=1 openssl req -x509 -new -nodes \
  -key universidad.key \
  -sha256 \
  -days 365 \
  -subj "/C=PE/ST=Ancash/L=Nuevo Chimbote/O=Universidad Nacional del Santa/OU=Certificacion Academica/CN=CA Raiz UNS/emailAddress=ca@uns.edu.pe" \
  -out universidad.crt

echo "== 3. Inspeccion del certificado =="
openssl x509 -in universidad.crt -noout -subject -issuer -startdate -enddate -serial
echo ""
openssl x509 -in universidad.crt -noout -fingerprint -sha256

echo ""
echo "OK -> Se generaron: universidad.key (privada) y universidad.crt (certificado)"
