# Sistema de Firma Digital de Documentos Electrónicos

Este proyecto implementa una plataforma web e interactiva para la firma y verificación digital de documentos PDF. Desarrollado con fines académicos para la **Guía de Práctica N° 10 de Seguridad Informática**, el sistema ilustra los principios criptográficos fundamentales de la **Infraestructura de Clave Pública (PKI)** y el no repudio.

---

## 🚀 Arquitectura del Sistema

El sistema se basa en un esquema híbrido de firma digital asimétrica:

```mermaid
graph TD
    A[Documento PDF] --> B[Calcular Hash SHA-256]
    B --> C[Firmar Hash con Clave Privada CA RSA-2048 PSS]
    C --> D[Generar Archivo de Firma .sig]
    A --> E[Generar Historial y Código QR]
    E --> F[QR de Verificación Pública]
```

### Componentes Criptográficos
1. **Algoritmo de Firma**: **RSA (Rivest-Shamir-Adleman)** con una longitud de clave de **2048 bits**.
2. **Esquema de Relleno**: **PSS (Probabilistic Signature Scheme)** de acuerdo con el estándar PKCS#1 v2.1. PSS es probabilístico y ofrece una seguridad demostrable superior frente al antiguo esquema determinista PKCS#1 v1.5.
3. **Función Hash**: **SHA-256** (Secure Hash Algorithm, 256 bits) para la generación de la huella digital del documento, garantizando resistencia a colisiones y preimágenes.
4. **Certificación X.509**: Simulación de una Autoridad Certificadora (CA) local mediante certificados X.509 autofirmados para validar la propiedad de la clave pública utilizada en la verificación.
5. **Verificación por Código QR**: Generación de códigos QR con datos firmados integrados (`ID`, `Fecha`, `Hash`, `URL de verificación`) que permiten comprobar la autenticidad e integridad del documento desde dispositivos externos.

---

## 📂 Estructura del Proyecto

```text
sistema_firma/
├── firma_digital.py        # Núcleo criptográfico (firma, verificación, hash y QR)
├── app.py                  # Servidor web Flask
├── pruebas_seguridad.py    # Actividad 6: Suite de pruebas de seguridad y robustez
├── generar_ca.sh           # Script en Bash para la generación de la CA con OpenSSL
├── generar_ca.bat          # Script en Batch (Windows) para la generación de la CA
├── requirements.txt        # Dependencias de Python
├── universidad.crt         # Certificado X.509 de la CA (Público)
├── universidad.key         # Clave privada de la CA (Generada localmente, EXCLUIDA de Git)
├── templates/              # Interfaz de usuario (Plantillas HTML estilizadas con Bootstrap)
│   ├── index.html          # Dashboard principal (Firmar / Verificar)
│   ├── resultado.html      # Pantalla con resultados de la firma/verificación y QR
│   └── historial.html      # Registro histórico de documentos procesados
├── repositorio/            # Almacén local de documentos firmados, firmas (.sig) y QRs
└── ejemplos/               # Recursos de prueba para demostración
    └── certificado_ejemplo.pdf
```

---

## 🛠️ Requisitos e Instalación

### Requisitos Previos
* **Python 3.10** o superior.
* **OpenSSL** instalado y accesible en la variable de entorno PATH (requerido para generar la Autoridad Certificadora).

### Paso 1: Clonar e instalar dependencias
Asegúrate de inicializar el entorno virtual y configurar el entorno de dependencias:

```bash
# Crear entorno virtual
python -m venv .venv

# Activar el entorno virtual
# En Windows (PowerShell):
.venv\Scripts\Activate.ps1
# En Linux/Mac/Git Bash:
source .venv/bin/activate

# Instalar dependencias requeridas
pip install -r requirements.txt
```

---

## ⚙️ Guía de Uso

### 1. Inicialización de la Autoridad Certificadora (CA)
Antes de firmar cualquier documento, se debe generar el par de claves de la CA. Este proceso crea el certificado público X.509 (`universidad.crt`) y la clave privada (`universidad.key`):

* **En Windows (CMD/PowerShell con OpenSSL):**
  ```cmd
  generar_ca.bat
  ```
* **En Linux / Mac / Git Bash:**
  ```bash
  bash generar_ca.sh
  ```

> [!WARNING]
> La clave privada `universidad.key` se genera localmente y **NUNCA** debe ser subida a repositorios públicos como GitHub. El archivo ya está configurado en `.gitignore`.

### 2. Pruebas por Consola (CLI)
Para ejecutar un flujo completo de firma, verificación y registro en consola:

```bash
python firma_digital.py
```

### 3. Suite de Pruebas de Seguridad (Actividad 6)
El script `pruebas_seguridad.py` simula tres escenarios de ataque o corrupción comunes en entornos reales para demostrar la robustez del sistema de firma digital:

```bash
python pruebas_seguridad.py
```

#### Escenarios evaluados:
* **Caso 1: Alteración del PDF**: Se modifica el contenido del PDF firmado agregando bytes al final. El sistema de verificación rechaza la firma (`FIRMA INVALIDA`).
* **Caso 2: Sustitución de Clave**: Un atacante intenta validar el documento firmado usando una clave pública ajena a la CA original. El sistema rechaza la firma (`FIRMA INVALIDA`).
* **Caso 3: Integridad de Bits**: Se altera un solo bit del documento. Se demuestra que el hash SHA-256 cambia drásticamente debido al efecto avalancha, invalidando cualquier firma previa.

### 4. Ejecución de la Aplicación Web (Flask)
Levanta el servidor web interactivo para procesar archivos de manera amigable:

```bash
python app.py
```

Accede a la interfaz a través de: `http://localhost:5000`

* **Firmar**: Sube cualquier documento PDF para obtener su hash SHA-256, el archivo de firma digital `.sig` descargable y el código QR de validación.
* **Verificar**: Sube el PDF junto con su correspondiente firma `.sig`. El servidor validará la firma contra el certificado público de la CA e indicará el estado de integridad.
* **Historial**: Consulta de manera persistente todos los registros de los documentos firmados y procesados.

---

## 🔒 Consideraciones de Seguridad y Buenas Prácticas

1. **Gestión de Llaves**: La seguridad de una firma digital reside exclusivamente en el secreto de la clave privada. Si `universidad.key` se ve comprometida, todo el sistema pierde su validez criptográfica.
2. **Entorno Académico**: Este sistema utiliza certificados autofirmados locales. Para una implementación en producción con validez legal (por ejemplo, en el marco de la IOFE de INDECOPI en Perú), es obligatorio utilizar certificados emitidos por una Entidad de Certificación Acreditada y firmadores con Sellado de Tiempo (Timestamping).
