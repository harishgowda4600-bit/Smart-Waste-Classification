from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent
ZIP_PATH = ROOT / 'data' / 'garbage_classification_dataset.zip'
DEST = ROOT / 'data' / 'garbage_classification'

if not ZIP_PATH.exists():
    raise FileNotFoundError(f'Dataset ZIP not found: {ZIP_PATH}')
DEST.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(ZIP_PATH) as zf:
    # Reject paths that could escape the destination directory.
    base = DEST.resolve()
    for member in zf.infolist():
        target = (DEST / member.filename).resolve()
        if base not in target.parents and target != base:
            raise RuntimeError(f'Unsafe ZIP member: {member.filename}')
    zf.extractall(DEST)
print(f'Dataset extracted to: {DEST}')
print('Expected image folder:', DEST / 'garbage_classification')
