#!/usr/bin/env python3
import csv
import json
import os
import sys
from pathlib import Path
import zipfile
import boto3
from botocore.exceptions import NoCredentialsError, ClientError

def create_zip_batches(json_files, batch_size, output_dir, prefix="batch"):
    """Crea archivos ZIP en lotes de tamaño especificado."""
    zip_files = []
    total_files = len(json_files)
    num_batches = (total_files + batch_size - 1) // batch_size

    print(f"\nCreando {num_batches} archivos ZIP de ~{batch_size} archivos cada uno...")

    for batch_num in range(num_batches):
        start_idx = batch_num * batch_size
        end_idx = min(start_idx + batch_size, total_files)
        batch_files = json_files[start_idx:end_idx]

        zip_filename = output_dir / f"{prefix}_{batch_num + 1:04d}.zip"

        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for json_file in batch_files:
                zipf.write(json_file, arcname=json_file.name)

        zip_files.append(zip_filename)
        print(f"  Creado: {zip_filename.name} ({len(batch_files)} archivos)")

    return zip_files

def upload_to_s3(file_path, bucket_name, s3_key=None, region='us-east-1', public=False):
    """Sube un archivo a S3 y retorna la URL."""
    if s3_key is None:
        s3_key = file_path.name

    try:
        s3_client = boto3.client('s3', region_name=region)

        # Subir archivo sin ACL (los buckets modernos no soportan ACLs por defecto)
        s3_client.upload_file(str(file_path), bucket_name, s3_key)

        if public:
            # URL pública directa (sin firma)
            # Nota: Requiere configurar bucket policy para acceso público
            url = f"https://{bucket_name}.s3.{region}.amazonaws.com/{s3_key}"
        else:
            # Generar URL pre-firmada válida por 7 días
            url = s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': bucket_name, 'Key': s3_key},
                ExpiresIn=604800  # 7 días
            )

        return url
    except NoCredentialsError:
        print("Error: No se encontraron credenciales de AWS")
        return None
    except ClientError as e:
        print(f"Error al subir a S3: {e}")
        return None

def authenticate_google_drive():
    """Autentica con Google Drive usando OAuth2."""
    gauth = GoogleAuth()

    # Intenta cargar credenciales guardadas
    gauth.LoadCredentialsFile("credentials.json")

    if gauth.credentials is None:
        # Si no hay credenciales, autentica
        gauth.LocalWebserverAuth()
    elif gauth.access_token_expired:
        # Si el token expiró, refresca
        gauth.Refresh()
    else:
        # Si las credenciales son válidas, autoriza
        gauth.Authorize()

    # Guarda las credenciales para la próxima vez
    gauth.SaveCredentialsFile("credentials.json")

    return GoogleDrive(gauth)

def upload_to_drive(drive, file_path, folder_id=None):
    """Sube un archivo a Google Drive."""
    file_name = file_path.name

    file_metadata = {
        'title': file_name
    }

    if folder_id:
        file_metadata['parents'] = [{'id': folder_id}]

    gfile = drive.CreateFile(file_metadata)
    gfile.SetContentFile(str(file_path))
    gfile.Upload()

    return gfile

def main():
    # === Validación de parámetros ===
    if len(sys.argv) < 3:
        print("Uso: python index.py <ruta_csv> <columna_json> [columna_nombre] [opciones]")
        print("\nOpciones:")
        print("  --zip              Crear archivos ZIP en lotes")
        print("  --batch-size=N     Archivos por ZIP (default: 25000)")
        print("  --upload-s3        Subir ZIPs a S3")
        print("  --bucket=NAME      Nombre del bucket S3")
        print("  --s3-prefix=PATH   Ruta dentro del bucket (opcional)")
        print("  --region=REGION    Región de AWS (default: us-east-2)")
        print("  --public           Hacer archivos públicos en S3 (URLs directas sin firma)")
        print("\nEjemplos:")
        print("  python index.py data.csv json_col --zip")
        print("  python index.py data.csv json_col id_col --zip --batch-size=10000")
        print("  python index.py data.csv json_col --zip --upload-s3 --bucket=my-bucket")
        sys.exit(1)

    csv_path = Path(sys.argv[1])
    json_column = sys.argv[2]

    # Parsear argumentos opcionales
    name_column = None
    create_zip = False
    batch_size = 25000  # Cambiado de 5000 a 25000
    upload_to_s3_flag = False
    bucket_name = None
    s3_prefix = None
    region = 'us-east-2'  # Cambiado de us-east-1 a us-east-2
    public_files = False

    for i in range(3, len(sys.argv)):
        arg = sys.argv[i]
        if arg == '--zip':
            create_zip = True
        elif arg == '--upload-s3':
            upload_to_s3_flag = True
        elif arg == '--public':
            public_files = True
        elif arg.startswith('--batch-size='):
            batch_size = int(arg.split('=', 1)[1])
        elif arg.startswith('--bucket='):
            bucket_name = arg.split('=', 1)[1]
        elif arg.startswith('--s3-prefix='):
            s3_prefix = arg.split('=', 1)[1]
        elif arg.startswith('--region='):
            region = arg.split('=', 1)[1]
        elif not arg.startswith('--'):
            name_column = arg

    if not csv_path.exists():
        print(f"Archivo no encontrado: {csv_path}")
        sys.exit(1)

    if upload_to_s3_flag and not bucket_name:
        print("Error: --upload-s3 requiere --bucket=NAME")
        sys.exit(1)

    output_dir = csv_path.with_suffix('')  # mismo nombre que el CSV, sin extensión
    output_dir.mkdir(parents=True, exist_ok=True)

    # Directorio para URLs y reportes
    reports_dir = output_dir.parent / f"{output_dir.name}_reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    print(f"Exportando JSONs a: {output_dir}")
    print(f"Reportes y URLs en: {reports_dir}")
    print(f"Columna de datos JSON: {json_column}")
    if name_column:
        print(f"Columna para nombre de archivo: {name_column}")
    if create_zip:
        print(f"Crear ZIPs en lotes: SI (tamano: {batch_size} archivos/ZIP)")
    if upload_to_s3_flag:
        print(f"Subir a S3: SI (bucket: {bucket_name}, region: {region})")
        if s3_prefix:
            print(f"Prefijo S3: {s3_prefix}")

    # === Procesamiento ===
    print("\n=== Generando archivos JSON ===")
    json_files = []

    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        count = 0

        for row in reader:
            try:
                # Obtener el JSON desde la columna indicada
                raw_data = row.get(json_column, '')
                if not raw_data:
                    continue

                # Intentar parsear el JSON
                try:
                    data = json.loads(raw_data)
                except json.JSONDecodeError:
                    # Si no es JSON válido, guardarlo como texto plano
                    data = {"raw_data": raw_data}

                # Determinar nombre de archivo
                base_name = row.get(name_column) if name_column and row.get(name_column) else f"row_{count+1}"
                file_path = output_dir / f"{base_name}.json"

                # Guardar archivo localmente
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)

                json_files.append(file_path)
                count += 1

                if count % 1000 == 0:
                    print(f"  Procesados: {count} archivos...")

            except Exception as e:
                print(f"Error en fila {count+1}: {e}")

    print(f"\nArchivos JSON generados: {count}")

    # === Crear ZIPs si está habilitado ===
    zip_files = []
    if create_zip and json_files:
        zip_prefix = csv_path.stem
        zip_files = create_zip_batches(json_files, batch_size, output_dir, prefix=zip_prefix)
        print(f"Total de ZIPs creados: {len(zip_files)}")

    # === Subir a S3 si está habilitado ===
    if upload_to_s3_flag and zip_files:
        print(f"\n=== Subiendo {len(zip_files)} ZIPs a S3 ===")
        download_urls = []

        for zip_file in zip_files:
            s3_key = f"{s3_prefix}/{zip_file.name}" if s3_prefix else zip_file.name
            print(f"Subiendo: {zip_file.name}...")

            url = upload_to_s3(zip_file, bucket_name, s3_key, region, public=public_files)
            if url:
                download_urls.append((zip_file.name, url))
                if public_files:
                    print(f"  URL publica generada")
                else:
                    print(f"  URL generada (valida 7 dias)")
            else:
                print(f"  Error al subir")

        # Guardar URLs en un archivo de texto en el directorio de reportes
        if download_urls:
            urls_file = reports_dir / "download_links.txt"
            with open(urls_file, 'w') as f:
                if public_files:
                    f.write("Enlaces de descarga publicos:\n\n")
                else:
                    f.write("Enlaces de descarga (validos por 7 dias):\n\n")
                for filename, url in download_urls:
                    f.write(f"{filename}:\n{url}\n\n")

            # También crear archivo solo con URLs (una por línea)
            urls_only_file = reports_dir / "urls.txt"
            with open(urls_only_file, 'w') as f:
                for filename, url in download_urls:
                    f.write(f"{url}\n")

            print(f"\nEnlaces guardados en: {urls_file}")
            print(f"URLs (solo enlaces) guardadas en: {urls_only_file}")
            print("\nEnlaces de descarga:")
            for filename, url in download_urls:
                print(f"\n{filename}:")
                print(f"  {url}")

    # === Limpieza: Borrar archivos JSON después de crear ZIPs ===
    if create_zip and json_files and upload_to_s3_flag:
        print(f"\n=== Limpiando archivos JSON locales ===")
        deleted_count = 0
        for json_file in json_files:
            try:
                if json_file.exists():
                    json_file.unlink()
                    deleted_count += 1
            except Exception as e:
                print(f"Error al borrar {json_file.name}: {e}")

        print(f"Archivos JSON eliminados: {deleted_count}/{len(json_files)}")
        print(f"Los ZIPs se mantienen en: {output_dir}")

    print(f"\n=== Proceso completado ===")

if __name__ == "__main__":
    main()
