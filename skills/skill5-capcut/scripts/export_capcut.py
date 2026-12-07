"""Export validated, final-timeline editing instructions to CapCut import files.

No video processing, speech recognition or CapCut project modification.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
from pathlib import Path
import shutil

STYLES = {'normal', 'red', 'green', 'quote', 'handwriting'}


def number(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f'{label}: expected finite number')
    return float(value)


def millis(value):
    return int(math.floor(value * 1000 + 0.5))


def timestamp(value):
    total = millis(value)
    seconds, ms = divmod(total, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f'{hours:02}:{minutes:02}:{seconds:02},{ms:03}'


def interval(row, duration, label):
    start, end = number(row['start'], label), number(row['end'], label)
    if not 0 <= start < end <= duration or millis(end) <= millis(start):
        raise ValueError(f'{label}: invalid or sub-millisecond interval')
    return start, end


def csv_text(columns, rows):
    target = io.StringIO(newline='')
    writer = csv.writer(target, lineterminator='\n')
    writer.writerow(columns)
    # Spreadsheet formula protection; SRT and JSON preserve original text.
    for row in rows:
        writer.writerow([("'" + v if isinstance(v, str) and v.lstrip().startswith(('=', '+', '-', '@')) else v) for v in row])
    return '\ufeff' + target.getvalue()


def prepare(plan):
    duration = number(plan['duration'], 'duration')
    if duration <= 0:
        raise ValueError('duration must be positive')
    rows, srt, bars = [], [], []
    previous_end = 0.0
    captions = plan['captions']
    if not isinstance(captions, list):
        raise ValueError('captions must be a list')
    for i, row in enumerate(captions, 1):
        start, end = interval(row, duration, f'caption {i}')
        if start < previous_end:
            raise ValueError(f'caption {i}: overlapping or unsorted captions')
        previous_end = end
        text = row['text']
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f'caption {i}: empty text')
        text = text.replace('\r\n', '\n').replace('\r', '\n').strip()
        if '\n\n' in text or '-->' in text or any(ord(c) < 32 and c not in '\n\t' for c in text):
            raise ValueError(f'caption {i}: invalid SRT text')
        style = row.get('style', 'normal')
        if style not in STYLES:
            raise ValueError(f'caption {i}: unknown style {style}')
        rows.append([i, start, end, style, text])
        srt.append(f'{i}\n{timestamp(start)} --> {timestamp(end)}\n{text}\n')
        if style == 'normal':
            if bars and millis(bars[-1][1]) == millis(start):
                bars[-1][1] = end
            else:
                bars.append([start, end])
    cuts, cursor = [], 0.0
    for i, segment in enumerate(plan.get('segments', []), 1):
        start = number(segment['source_in'], f'segment {i}')
        end = number(segment['source_out'], f'segment {i}')
        if not 0 <= start < end:
            raise ValueError(f'segment {i}: invalid source range')
        cuts.append([i, start, end, round(cursor, 6), round(cursor + end - start, 6)])
        cursor += end - start
    if cuts and abs(cursor - duration) > 0.001:
        raise ValueError('segment total does not match final duration')
    cues = []
    for i, cue in enumerate(plan.get('cues', []), 1):
        start, end = interval(cue, duration, f'cue {i}')
        if cue['kind'] not in {'title', 'guide', 'mask'} or not isinstance(cue['text'], str):
            raise ValueError(f'cue {i}: invalid kind/text')
        cues.append([i, start, end, cue['kind'], cue['text']])
    style = plan.get('style', {})
    if not isinstance(style, dict):
        raise ValueError('style must be an object')
    return {
        'captions.srt': '\n'.join(srt),
        'captions.csv': csv_text(['id', 'start', 'end', 'style', 'text'], rows),
        'caption_bar_intervals.csv': csv_text(['start', 'end'], bars),
        'cuts.csv': csv_text(['id', 'source_in', 'source_out', 'timeline_in', 'timeline_out'], cuts),
        'cues.csv': csv_text(['id', 'start', 'end', 'kind', 'text'], cues),
        'style.json': json.dumps(style, ensure_ascii=False, indent=2) + '\n',
        'edit-plan.json': json.dumps(plan, ensure_ascii=False, indent=2, allow_nan=False) + '\n',
    }


def export(plan, out):
    files = prepare(plan)  # validate everything before making output
    root = Path(__file__).resolve().parents[1]
    files['IMPORT.md'] = (root / 'references/capcut-workflow.md').read_text(encoding='utf-8')
    asset = root / 'assets/caption-bar-1480x88.png'
    if not asset.is_file():
        raise ValueError('caption bar asset missing; reinstall package')
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    for name, content in files.items():
        (out / name).write_text(content, encoding='utf-8', newline='\n')
    shutil.copy2(asset, out / asset.name)
    return len(files) + 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding='utf-8-sig'))
        count = export(plan, args.out)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(1, f'Export failed: {exc}\n')
    print(f'Exported {count} files: {args.out.resolve()}')
    print('CapCut import, styling and playback verification are still required.')


if __name__ == '__main__':
    main()
