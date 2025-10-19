# CSV to JSON + ZIP + S3 Uploader

Script multiplataforma para convertir filas de un CSV con columnas JSON en archivos JSON individuales, comprimirlos en lotes ZIP y subirlos a AWS S3 con enlaces de descarga públicos.

## Características

- ✅ Convierte columnas JSON de CSV en archivos JSON individuales
- ✅ Crea ZIPs en lotes configurables (default: 25,000 archivos por ZIP)
- ✅ Sube automáticamente a AWS S3
- ✅ Genera URLs públicas de descarga ( 7 dias)
- ✅ Limpieza automática de archivos JSON locales después de subir
- ✅ Reportes separados con enlaces de descarga
- ✅ Compatible con Linux, Mac y Windows

---

## Instalación

### 1. Configurar entorno virtual

#### Linux / Mac

**Opción A: Script automático**
```bash
# Primero instala python3-venv si no lo tienes (solo Ubuntu/Debian)
sudo apt install python3.12-venv

# Luego ejecuta el setup
bash setup.sh
```

**Opción B: Manual**
```bash
# Crear entorno virtual
python3 -m venv venv

# Activar entorno virtual
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

#### Windows

**Opción A: Script automático**
```cmd
setup.bat
```

**Opción B: Manual**
```cmd
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

---

## 2. Configurar credenciales de AWS

Necesitas tener tus credenciales de AWS (Access Key ID y Secret Access Key) configuradas en tu sistema.

### Opción A: Archivo de credenciales (Recomendado)

#### Linux / Mac

1. Crea el directorio:
```bash
mkdir -p ~/.aws
```

2. Crea el archivo de credenciales:
```bash
nano ~/.aws/credentials
```

Contenido (reemplaza con tus credenciales):
```ini
[default]
aws_access_key_id = TU_ACCESS_KEY_AQUI
aws_secret_access_key = TU_SECRET_KEY_AQUI
```

3. Crea el archivo de configuración:
```bash
nano ~/.aws/config
```

Contenido:
```ini
[default]
region = us-east-2
output = json
```

4. Protege los archivos:
```bash
chmod 600 ~/.aws/credentials ~/.aws/config
```

#### Windows

1. Crea el directorio:
```cmd
mkdir %USERPROFILE%\.aws
```

2. Crea el archivo de credenciales:
```cmd
notepad %USERPROFILE%\.aws\credentials
```

Contenido (reemplaza con tus credenciales):
```ini
[default]
aws_access_key_id = TU_ACCESS_KEY_AQUI
aws_secret_access_key = TU_SECRET_KEY_AQUI
```

3. Crea el archivo de configuración:
```cmd
notepad %USERPROFILE%\.aws\config
```

Contenido:
```ini
[default]
region = us-east-2
output = json
```

### Opción B: Variables de entorno (Temporal)

#### Linux / Mac
```bash
export AWS_ACCESS_KEY_ID=TU_ACCESS_KEY_AQUI
export AWS_SECRET_ACCESS_KEY=TU_SECRET_KEY_AQUI
export AWS_DEFAULT_REGION=us-east-2
```

#### Windows PowerShell
```powershell
$env:AWS_ACCESS_KEY_ID="TU_ACCESS_KEY_AQUI"
$env:AWS_SECRET_ACCESS_KEY="TU_SECRET_KEY_AQUI"
$env:AWS_DEFAULT_REGION="us-east-2"
```

#### Windows CMD
```cmd
set AWS_ACCESS_KEY_ID=TU_ACCESS_KEY_AQUI
set AWS_SECRET_ACCESS_KEY=TU_SECRET_KEY_AQUI
set AWS_DEFAULT_REGION=us-east-2
```

---

## Uso

### Activar entorno virtual

#### Linux / Mac
```bash
source venv/bin/activate
```

O usa el script helper:
```bash
./run.sh [argumentos]
```

#### Windows
```cmd
venv\Scripts\activate
```

---

## Ejemplos de uso

### Uso básico (solo generar archivos JSON localmente)

**Linux/Mac:**
```bash
python3 index.py archivo.csv columna_json
```

**Windows:**
```cmd
python index.py archivo.csv columna_json
```

### Uso completo recomendado (con S3 y URLs públicas)

**Linux/Mac:**
```bash
./run.sh datos.csv json id --zip --upload-s3 --bucket=mi-bucket --public
```

**Windows:**
```cmd
python index.py datos.csv json id --zip --upload-s3 --bucket=mi-bucket --public
```

Esto:
- Genera archivos JSON nombrados por la columna `id`
- Crea ZIPs de 25,000 archivos cada uno
- Sube los ZIPs a S3
- Genera URLs públicas de descarga
- Borra los archivos JSON locales (deja solo ZIPs)
- Guarda las URLs en directorio `_reports/`

### Otros ejemplos

**Cambiar el tamaño de los lotes:**
```bash
python index.py archivo.csv columna_json --zip --batch-size=10000
```

**Subir a una carpeta específica dentro del bucket:**
```bash
python index.py archivo.csv columna_json --zip --upload-s3 --bucket=mi-bucket --s3-prefix=exports/2024
```

**Especificar región de AWS diferente:**
```bash
python index.py archivo.csv columna_json --zip --upload-s3 --bucket=mi-bucket --region=us-west-2
```

---

## Parámetros

### Requeridos:
- `archivo.csv`: Ruta al archivo CSV
- `columna_json`: Nombre de la columna que contiene el JSON

### Opcionales:
- `columna_nombre`: Columna a usar como nombre del archivo (posicional, sin --)
- `--zip`: Crear archivos ZIP en lotes
- `--batch-size=N`: Número de archivos por ZIP (default: 25000)
- `--upload-s3`: Subir los ZIPs a AWS S3
- `--bucket=NAME`: Nombre del bucket S3 (requerido si usas --upload-s3)
- `--s3-prefix=PATH`: Ruta/carpeta dentro del bucket (opcional)
- `--region=REGION`: Región de AWS (default: us-east-2)
- `--public`: Generar URLs públicas directas

---

## Estructura de archivos generados

Después de ejecutar el script:

```
.
├── datos.csv                    (tu archivo original)
├── datos/                       (directorio temporal)
│   ├── datos_0001.zip          (ZIPs con JSONs)
│   ├── datos_0002.zip
│   └── ...
└── datos_reports/               (directorio de reportes)
    ├── download_links.txt      (URLs con nombres de archivo)
    └── urls.txt                (solo URLs, una por línea)
```

**Nota:** Los archivos JSON individuales se borran automáticamente después de subirlos a S3 para ahorrar espacio.

---

## Ejemplo completo

Si tienes un CSV llamado `usuarios.csv` con 100,000 filas:

```csv
id,nombre,data_json
550e8400-e29b-41d4-a716-446655440000,usuario1,"{""email"":""test@example.com""}"
550e8400-e29b-41d4-a716-446655440001,usuario2,"{""email"":""test2@example.com""}"
...
```

Ejecuta:

**Linux/Mac:**
```bash
./run.sh usuarios.csv data_json id --zip --upload-s3 --bucket=my-exports --public
```

**Windows:**
```cmd
python index.py usuarios.csv data_json id --zip --upload-s3 --bucket=my-exports --public
```

Esto generará:
- `usuarios/` (carpeta local con 4 ZIPs de ~25,000 archivos cada uno)
- `usuarios_reports/download_links.txt` (URLs con descripción)
- `usuarios_reports/urls.txt` (solo URLs para compartir)
- Archivos JSON se borran automáticamente después de crear ZIPs y subirlos

---

## Output esperado

```
Exportando JSONs a: usuarios
Reportes y URLs en: usuarios_reports
Columna de datos JSON: data_json
Columna para nombre de archivo: id
Crear ZIPs en lotes: SI (tamano: 25000 archivos/ZIP)
Subir a S3: SI (bucket: my-exports, region: us-east-2)

=== Generando archivos JSON ===
  Procesados: 1000 archivos...
  Procesados: 2000 archivos...
  ...
  Procesados: 100000 archivos...

Archivos JSON generados: 100000

Creando 4 archivos ZIP de ~25000 archivos cada uno...
  Creado: usuarios_0001.zip (25000 archivos)
  Creado: usuarios_0002.zip (25000 archivos)
  Creado: usuarios_0003.zip (25000 archivos)
  Creado: usuarios_0004.zip (25000 archivos)
Total de ZIPs creados: 4

=== Subiendo 4 ZIPs a S3 ===
Subiendo: usuarios_0001.zip...
  URL publica generada
Subiendo: usuarios_0002.zip...
  URL publica generada
...

Enlaces guardados en: usuarios_reports/download_links.txt
URLs (solo enlaces) guardadas en: usuarios_reports/urls.txt

Enlaces de descarga:

usuarios_0001.zip:
  https://my-exports.s3.us-east-2.amazonaws.com/usuarios_0001.zip

usuarios_0002.zip:
  https://my-exports.s3.us-east-2.amazonaws.com/usuarios_0002.zip

...

=== Limpiando archivos JSON locales ===
Archivos JSON eliminados: 100000/100000
Los ZIPs se mantienen en: usuarios

=== Proceso completado ===
```

---

## Troubleshooting

### Error: "No se encontraron credenciales de AWS"
- Verifica que configuraste `~/.aws/credentials` (Linux/Mac) o `%USERPROFILE%\.aws\credentials` (Windows)
- O que definiste las variables de entorno correctamente

### Error: "The AWS Access Key Id you provided does not exist"
- Las credenciales son incorrectas
- Verifica que no haya espacios extra en el archivo credentials

### Error: "Access Denied" al subir a S3
- Tu usuario AWS no tiene permisos sobre el bucket
- El bucket no existe o está en otra región

### Las URLs públicas no funcionan
- Necesitas configurar bucket policy en S3 console para permitir acceso público
- Verifica que "Block public access" esté desactivado en el bucket
