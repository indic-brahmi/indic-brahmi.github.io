"""Build the desktop download and optionally the portable editor and About page."""
import argparse
import base64
import json
from pathlib import Path
from struct import unpack_from
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, BadZipFile

from profiles import FAMILIES, HERE, OUT, ROOT


def font_bundle():
    """Keep the existing archive when the font, licence and sample bytes match."""
    dest = ROOT / 'Indic-Brahmi-Fonts.zip'
    paths = [ROOT / 'OFL.txt', ROOT / 'Indic-Brahmi.png']
    paths += [OUT / (name + '.ttf') for name in sorted(FAMILIES)]
    entries = {'Indic Brahmi/' + p.name: p for p in paths}
    if dest.exists():
        try:
            with ZipFile(dest) as archive:
                if archive.namelist() == list(entries) and all(
                    archive.getinfo(name).compress_type == ZIP_DEFLATED
                    and archive.read(name) == p.read_bytes() for name, p in entries.items()
                ):
                    return dest
        except BadZipFile:
            pass
    temp = dest.with_suffix('.zip.tmp')
    with ZipFile(temp, 'w') as archive:
        for name, path in entries.items():
            info = ZipInfo(name)
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
    temp.replace(dest)
    return dest


def portable(directory):
    """Include one copy of the ZIP only in the separately exported offline file."""
    directory = directory.resolve()
    if directory == ROOT:
        raise ValueError('Choose a separate output directory for the portable edition.')
    directory.mkdir(parents=True, exist_ok=True)
    bundle = font_bundle()
    data = bundle.read_bytes()
    ranges = {}
    # The individual downloads reuse each font's compressed bytes in the ZIP.
    with ZipFile(bundle) as archive:
        for info in archive.infolist():
            if not info.filename.endswith('.ttf'):
                continue
            start = info.header_offset
            name_len, extra_len = unpack_from('<HH', data, start + 26)
            offset = start + 30 + name_len + extra_len
            ranges[Path(info.filename).name] = [offset, info.compress_size, info.file_size]
    payload = base64.b64encode(data).decode('ascii')
    script = (HERE / 'offline_downloads.js').read_text(encoding='utf8')
    extra = (f'<script id="desktopZip" type="application/octet-stream">{payload}</script>\n'
             f'<script id="desktopRanges" type="application/json">{json.dumps(ranges)}</script>\n'
             f'<script id="offlineDownloads">{script}</script>\n')
    page = (ROOT / 'index.html').read_text(encoding='utf8')
    marker = '<script type="application/json" id="docData">'
    assert page.count(marker) == 1
    dest = directory / 'Indic-Brahmi.html'
    dest.write_text(page.replace(marker, extra + marker), encoding='utf8')
    print(dest.name, dest.stat().st_size, 'bytes')
    # The portable directory has the named editor instead of index.html.
    about = (ROOT / 'about.html').read_text(encoding='utf8')
    companion = directory / 'about.html'
    companion.write_text(about.replace('href="index.html', 'href="Indic-Brahmi.html'), encoding='utf8')
    print(companion.name, companion.stat().st_size, 'bytes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='Output folder outside the site root')
    portable(parser.parse_args().directory)
