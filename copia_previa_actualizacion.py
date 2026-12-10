"""Copia preventiva NO destructiva de la carpeta Datos antes de actualizar.
No sustituye la función Copia de seguridad de Recambios; es una segunda protección.
Python 3.11+, solo biblioteca estándar. No modifica ni borra origen.
"""
from __future__ import annotations

import os
from pathlib import Path
import sqlite3
import sys
import tempfile
from datetime import datetime
from zipfile import ZipFile, ZIP_DEFLATED


def main() -> int:
    if sys.version_info < (3, 11) or os.name != 'nt':
        print('ERROR: se requiere Python 3.11+ en Windows.')
        return 2
    base = Path(os.environ.get('LOCALAPPDATA', str(Path.home() / 'AppData' / 'Local'))) / 'Recambios'
    datos = base / 'Datos'
    if not datos.is_dir():
        print('No hay carpeta Datos de la instalación anterior. No hay datos que copiar.')
        return 0
    destino = base / 'Copias_antes_de_actualizar'
    destino.mkdir(parents=True, exist_ok=True)
    nombre = 'Datos_Recambios_antes_V029_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '.zip'
    archivo = destino / nombre
    temporal = destino / (nombre + '.tmp')
    try:
        # Snapshot SQLite consistente, sin copiar archivos -wal/-shm.
        with tempfile.TemporaryDirectory(prefix='recambios_copia_') as tempdir:
            snapshot = Path(tempdir) / 'inventario.sqlite3'
            original_db = datos / 'inventario.sqlite3'
            if original_db.is_file():
                with sqlite3.connect(str(original_db)) as src:
                    with sqlite3.connect(str(snapshot)) as dst:
                        src.backup(dst)
            with ZipFile(temporal, 'w', compression=ZIP_DEFLATED, compresslevel=6) as archive:
                if original_db.is_file():
                    archive.write(snapshot, arcname='Datos/inventario.sqlite3')
                for file in sorted(datos.rglob('*')):
                    if not file.is_file():
                        continue
                    # Nunca seguir un enlace simbólico fuera de la carpeta del usuario.
                    if file.is_symlink() or any(part.is_symlink() for part in file.parents if part != datos):
                        raise RuntimeError(f'No se admite un enlace simbólico: {file}')
                    if file.name in ('inventario.sqlite3', 'inventario.sqlite3-wal', 'inventario.sqlite3-shm'):
                        if file.parent == datos:
                            continue
                    archive.write(file, arcname='Datos/' + file.relative_to(datos).as_posix())
            with ZipFile(temporal, 'r') as archive:
                corrupted = archive.testzip()
                if corrupted is not None:
                    raise RuntimeError('Fallo al comprobar la entrada ' + corrupted)
            os.replace(temporal, archivo)
        print('Copia preventiva comprobada:')
        print(archivo)
        print('Conserva este ZIP. Contiene la carpeta Datos para restauración manual.')
        return 0
    except Exception as exc:
        print(f'ERROR: {type(exc).__name__}: {exc}', file=sys.stderr)
        try:
            temporal.unlink(missing_ok=True)
        except OSError:
            pass
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
