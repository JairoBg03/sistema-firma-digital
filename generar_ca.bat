@echo off
setlocal
REM Actividad 3 - Autoridad Certificadora Local (Windows CMD / PowerShell)
REM Localiza OpenSSL automaticamente: primero en el PATH, luego en la
REM instalacion de Git (que incluye openssl.exe).

where openssl >nul 2>&1
if %errorlevel%==0 (
    set "OPENSSL=openssl"
) else if exist "C:\Program Files\Git\usr\bin\openssl.exe" (
    set "OPENSSL=C:\Program Files\Git\usr\bin\openssl.exe"
) else if exist "C:\Program Files\Git\mingw64\bin\openssl.exe" (
    set "OPENSSL=C:\Program Files\Git\mingw64\bin\openssl.exe"
) else (
    echo ERROR: No se encontro OpenSSL.
    echo Instala OpenSSL o usa Git Bash con el script generar_ca.sh
    pause
    exit /b 1
)
echo Usando OpenSSL: %OPENSSL%
echo.

echo == 1. Generando clave privada RSA-2048 ==
"%OPENSSL%" genrsa -out universidad.key 2048
if errorlevel 1 goto error
dir /b universidad.key

echo.
echo == 2. Creando certificado raiz X.509 (valido 365 dias) ==
"%OPENSSL%" req -x509 -new -nodes -key universidad.key -sha256 -days 365 ^
  -subj "/C=PE/ST=Ancash/L=Nuevo Chimbote/O=Universidad Nacional del Santa/OU=Certificacion Academica/CN=CA Raiz UNS/emailAddress=ca@uns.edu.pe" ^
  -out universidad.crt
if errorlevel 1 goto error

echo.
echo == 3. Inspeccion del certificado ==
"%OPENSSL%" x509 -in universidad.crt -noout -subject -issuer -startdate -enddate -serial
"%OPENSSL%" x509 -in universidad.crt -noout -fingerprint -sha256

echo.
echo OK - Se generaron: universidad.key (privada) y universidad.crt (certificado)
pause
exit /b 0

:error
echo.
echo ERROR: Fallo la ejecucion de OpenSSL. Revisa los mensajes anteriores.
pause
exit /b 1
