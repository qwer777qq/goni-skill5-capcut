"""Create a portable release from an explicit source allowlist (no private media)."""
from pathlib import Path
import argparse
import hashlib
import re
import zipfile

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / 'skills/skill5-capcut'
TOP = ['README.md', 'LICENSE', 'install.cmd', 'install.ps1', 'VERIFICATION.md', 'build_release.py']


def sources():
    items = [ROOT / name for name in TOP]
    items += list((ROOT / 'tests').glob('*.py'))
    items += [p for p in SKILL.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc']
    return sorted(items)


def guide():
    parts = [(ROOT / 'README.md').read_text(encoding='utf-8')]
    # Standalone guide embeds all references so it works without the ZIP.
    skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
    parts.append(skill.split('---', 2)[2].strip())
    for path in sorted((SKILL / 'references').glob('*.md')):
        parts.append(path.read_text(encoding='utf-8'))
    parts.append((ROOT / 'VERIFICATION.md').read_text(encoding='utf-8'))
    text = '\n\n---\n\n'.join(parts)
    base = 'https://github.com/qwer777qq/goni-skill5-capcut/blob/main/'
    def link(match):
        label, path = match.groups()
        if path.startswith(('http:', 'https:', '#')):
            return match.group(0)
        if path.startswith('references/'):
            path = 'skills/skill5-capcut/' + path
        return f'[{label}]({base}{path})'
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, text)


def build(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    document = out / 'Skill5-CapCut-Guide.md'
    document.write_text(guide(), encoding='utf-8', newline='\n')
    archive = out / 'Skill5-CapCut-v1.0.1.zip'
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
        for path in sources():
            z.write(path, 'Skill5-CapCut/' + path.relative_to(ROOT).as_posix())
        z.write(document, 'Skill5-CapCut/' + document.name)
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:
            raise RuntimeError('ZIP integrity failure')
    checksums = out / 'SHA256SUMS.txt'
    checksums.write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in [archive, document]), encoding='utf-8')
    print(f'Built: {archive}\nGuide: {document}\nSHA256: {checksums}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    build(parser.parse_args().out)
