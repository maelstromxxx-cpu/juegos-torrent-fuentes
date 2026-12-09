"""Genera un índice de catálogos JSON autorizados para distribución."""
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent


def main():
    files = sorted((ROOT / 'catalogos').glob('*.json'))
    if not files:
        raise ValueError('No hay archivos JSON en catalogos.')
    entries = []
    for path in files:
        # Normalizar CRLF a LF para coincidir con los bytes publicados por Git.
        raw = path.read_bytes().replace(b'\r\n', b'\n')
        data = json.loads(raw.decode('utf-8-sig'))
        records = data if isinstance(data, list) else data.get('downloads') if isinstance(data, dict) else None
        if not isinstance(records, list) or not all(isinstance(r, dict) for r in records):
            raise ValueError(f'Formato incorrecto: {path.name}')
        entries.append({'archivo': path.relative_to(ROOT).as_posix(), 'registros': len(records), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
        print(f'{path.name}: {len(records)} registros')
    index = {'version': 1, 'actualizado': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'catalogos': entries}
    tmp = ROOT / 'indice.json.tmp'
    tmp.write_text(json.dumps(index, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    tmp.replace(ROOT / 'indice.json')
    print(f'Indice generado: {len(entries)} archivos, {sum(e["registros"] for e in entries)} registros.')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(f'ERROR: {exc}')
        raise SystemExit(1)
