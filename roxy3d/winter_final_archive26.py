"""Sign every native file and return only bytes not already verified in the download mirror."""
import hashlib
import json
import tarfile
from pathlib import Path


def digest(path):
    value=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''):
            value.update(chunk)
    return value.hexdigest()


def write_archive(work):
    root=work/'result'
    receipt=root/'SHA256SUMS'
    files=sorted(p for p in root.rglob('*') if p.is_file() and p!=receipt)
    hashes={p.relative_to(root).as_posix():digest(p) for p in files}
    receipt.write_text(''.join(f'{v}  ./{k}\n' for k,v in hashes.items()),encoding='ascii')
    mirror_file=work/'mirror-hashes.json'
    mirror=json.loads(mirror_file.read_bytes()) if mirror_file.exists() else {}
    needed=[p for p in files if mirror.get(p.relative_to(root).as_posix())!=hashes[p.relative_to(root).as_posix()]]
    partial=work/'result.tar.partial'
    with tarfile.open(partial,'w') as archive:
        for path in [receipt,*needed]:
            archive.add(path,arcname=path.relative_to(work).as_posix(),recursive=False)
    partial.replace(work/'result.tar')
    print('Signed',len(files),'native files; returning',len(needed),'new or changed files',flush=True)


if __name__=='__main__':write_archive(Path(__file__).resolve().parent)
