"""Stage immutable legacy camera/packing code for A05, or seal the finished offline bundles."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

sys.dont_write_bytecode = True
cli = argparse.ArgumentParser()
cli.add_argument('root', type=Path)
cli.add_argument('--seal', action='store_true')
cli.add_argument('--pack-final', choices=['fly', 'shots'])
args = cli.parse_args()
root = args.root.resolve()
fly, aud = root / 'fly/v11', root / 'aud111'


def pack_final():
    from verify_a05_final import verify
    which = args.pack_final
    folder = fly if which == 'fly' else aud
    source = folder / f'cloud-{which}-final' / ('flythrough67-final' if which == 'fly' else 'aud101-final')
    data = json.loads((source / 'frames.json').read_bytes())
    count = 1600 if which == 'fly' else 873
    assert data['quality'] == 'final' and data['global_indices'] == list(range(1, count+1))
    assert all(r['probe']['passed'] and r['resolution'] == [1920,1080] for r in data['frames'])
    ffmpeg = next((root / 'qa-night/page-filters-28nov/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe'))
    command = [sys.executable, '-B', str(folder/'pack_page.py'), '--src', str(source)]
    if which == 'shots':
        command += ['--label', 'final']
    subprocess.run(command, env=dict(os.environ, FFMPEG=str(ffmpeg)), check=True)
    dest = folder / 'page/final'
    if which == 'shots':
        for name in ['hold_t2.png','hold_t2@2x.png','hold_t2.json']:
            shutil.copyfile(source/'hold'/name, dest/name)
        for stem in ['t1','t2','t3']:
            name = stem + '_screen_corners.json'
            assert (source/name).read_bytes() == (folder/name).read_bytes()
            shutil.copyfile(source/name, dest/name)
    live = root / ('fly/transition' if which == 'fly' else 'aud101/page/final')
    report = verify(ffmpeg, dest, live, data['frames'], which == 'shots')
    if which == 'fly':
        target = root / 'fly/transition-v11'
        target.mkdir(exist_ok=True)
        for name in ('transition.webm', 'transition-camera.json'):
            output = target / name
            pending = output.with_suffix('.partial')
            shutil.copyfile(dest / name, pending)
            if hashlib.sha256(pending.read_bytes()).digest() != hashlib.sha256((dest / name).read_bytes()).digest():
                raise ValueError(f'Transfer checksum mismatch for {name}')
            pending.replace(output)
        dest = target
    record = root / f'qa-night/videos-29nov/{which}-final-decode.json'
    record.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    return dest


if args.pack_final:
    print(pack_final())
    sys.exit()


def adapt(source, dest, edits):
    body = source.read_text(encoding='utf-8')
    for old, new in edits:
        if old not in body:
            raise ValueError(f'{source.name} no longer contains {old!r}')
        body = body.replace(old, new)
    dest.write_text(body, encoding='utf-8', newline='\n')


def seal(folder, names):
    paths = [folder / n for n in names] + sorted((folder / 'endpoints').glob('*.png'))
    paths += [folder / 'endpoints/provenance.json']
    assert len(list((folder / 'endpoints').glob('*.png'))) == 6
    def sha(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()
    manifest = {p.relative_to(folder).as_posix(): sha(p) for p in paths}
    mp = folder / 'bundle-manifest.json'
    mp.write_text(json.dumps(manifest, indent=2) + '\n', newline='\n')
    sums = folder / 'BUNDLE-SHA256SUMS'
    sums.write_text(''.join(f'{digest}  {name}\n' for name, digest in
                            sorted({**manifest, mp.name: sha(mp)}.items())), newline='\n')
    target = folder / 'roxy-cloud-bundle-a05.tar.gz'
    pending = target.with_suffix('.partial')
    with tarfile.open(pending, 'w:gz', compresslevel=4) as archive:
        for path in [*paths, mp, sums]:
            archive.add(path, 'bundle/' + path.relative_to(folder).as_posix())
    sys.path.insert(0, str(root / 'cloud'))
    from multi import validate_archive
    digest, total = validate_archive(pending)
    assert total == (1600 if folder == fly else 873)
    pending.replace(target)
    target.with_suffix('.gz.sha256').write_text(f'{digest}  {target.name}\n', newline='\n')


def stage(folder, source, scenes, routes):
    common = ['pipeline.py', 'compress_depth65.py', 'run.sh', 'watchdog.sh']
    if args.seal:
        seal(folder, [*common, *routes, *scenes, 'render67.py', 'README.md', 'probe_reference.npz'])
        return
    for name in [*common, *routes]:
        shutil.copyfile(source / name, folder / name)
    # The auditorium renderer publishes the native plate before its 1x
    # companion. Build our local 2x2 reduction only during that interval.
    suffix = '' if folder == fly else '_dim'
    plate_name = f'cinema_draft_15{suffix}.png'
    plate = root / 'qa11' / plate_name
    if not plate.is_file():
        from PIL import Image
        import numpy as np
        native = root / 'qa11' / f'cinema_draft_15{suffix}@2x.png'
        if native.is_file():
            plate = root / 'qa-night/videos-29nov' / plate_name
            with Image.open(native) as image:
                pixels = np.asarray(image.convert('RGB'), np.uint16)
            assert pixels.shape == (2160, 3840, 3)
            reduced = ((pixels.reshape(1080, 2, 1920, 2, 3).sum(axis=(1, 3)) + 2) // 4).astype('uint8')
            Image.fromarray(reduced).save(plate)
    if folder == fly:
        edits = [('if o.visible_camera!=want:o.visible_camera=want',
                  'if o.visible_camera!=want:o.visible_camera=want\n'
                  "        if self.part=='A':\n"
                  "            self.sc.objects['P8 enclosing indigo cloud sky'].visible_camera = not (kind=='depth' and sc.frame_current<=87)"),
                 ("if n.type=='BSDF_PRINCIPLED':n.inputs['Emission Strength'].default_value=2.2*level",
                  "if n.type=='BSDF_PRINCIPLED':\n"
                  "                    emission = n.inputs['Emission Strength']\n"
                  "                    if emission.is_linked:\n"
                  "                        factor = emission.links[0].from_node\n"
                  "                        assert factor.type == 'MATH' and factor.operation == 'MULTIPLY'\n"
                  "                        factor.inputs[1].default_value = level\n"
                  "                    else: emission.default_value=2.2*level")]
        adapt(source / 'make_endpoints97.py', folder / 'make_endpoints.py', [
            ('out10s', 'out10t'), ('out10ps', 'out10tps'), ('out10m', 'out10tm'),
            ('out10l', 'out10tl'), ('qa11/cinema_draft_14.png', plate.relative_to(root).as_posix())])
        adapt(source / 'build_transition97.py', folder / 'pack_page.py', [
            ("os.path.join(V10, '..', 'transition97')", "os.path.join(V10, 'page', 'final')")])
    else:
        edits = [('aud101.blend', 'aud111.blend')]
        (folder / 'checks').mkdir(exist_ok=True)
        adapt(source / 'make_plates101.py', folder / 'make_endpoints.py', [
            ('cinema_draft_14_dim', 'cinema_draft_15_dim'),
            ("src1=QA/'cinema_draft_15_dim.png'", "src1=R/" + repr(plate.relative_to(root).as_posix())),
            ("QA/'cinema_layout_14.json'", "(QA/'cinema_layout_15.json' if (QA/'cinema_layout_15.json').exists() else QA/'cinema_layout_14.json')")])
        shutil.copyfile(source / 'build_page101.py', folder / 'pack_page.py')
    adapt(source / 'render67.py', folder / 'render67.py', edits)
    (folder / 'README.md').write_text(
        '# DinkDonk Cinema moody transitions\n\n' +
        ('Fly v11. Route 97b. Moody lobby, then lights-up auditorium. Opaque depth excludes the sky dome in frames 1 through 87.\n'
         if folder == fly else 'Aud111. The three Film-phase camera paths from Brief 101. Moody auditorium with house lights down. The green screen, hold and opaque depth use the original pipeline.\n'),
        newline='\n')


if args.seal:
    import numpy as np
    refs = fly / 'cloud-drafts/flythrough67-draft/references'
    with np.load(refs/'A.npz') as a, np.load(refs/'B.npz') as b:
        np.savez_compressed(fly/'probe_reference.npz', A=a['A'], B=b['B'])
    shutil.copyfile(refs/'film.npz', aud/'probe_reference.npz')

stage(fly, root / 'fly/v10', ['production_A.blend', 'production_B.blend'],
      ['camera_path.json', 'mapping.json', 'bus_path.json', 'car_path.json'])
stage(aud, root / 'aud101', ['aud111.blend'],
      ['camera_path.json', 't1_screen_corners.json', 't2_screen_corners.json', 't3_screen_corners.json'])
