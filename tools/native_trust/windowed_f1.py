"""F1 launcher hook. Run inside the ephemeral bwrap overlay before starting Proton."""
import os
from pathlib import Path
import re
import sys

SECTION = rb'[Software\\Wow6432Node\\PlayOnlineUS\\SquareEnix\\FinalFantasyXI]'


def windowed(data):
    if data.count(SECTION) != 1:
        raise ValueError('expected one FFXI section')
    head, section = data.split(SECTION)
    settings, sep, tail = section.partition(b'\n[')
    updated, count = re.subn(rb'(?m)^"0034"=dword:0000000[01]$', b'"0034"=dword:00000001', settings)
    if count != 1:
        raise ValueError('unexpected FFXI display mode')
    return head + SECTION + updated + sep + tail


def main():
    prefix = Path(os.environ['STEAM_COMPAT_DATA_PATH']).resolve(strict=True)
    original = Path.home() / 'LandSandBoat/client/pfx/system.reg'
    reg = prefix / 'pfx/system.reg'
    if (prefix.parts[-2:] != ('cgs-f1-test', 'client') or reg.resolve() != reg
            or not any(row.split()[4] == str(prefix) and ' - overlay ' in row
                       for row in Path('/proc/self/mountinfo').read_text().splitlines())):
        raise RuntimeError('missing disposable F1 overlay')
    data = original.read_bytes()
    if reg.read_bytes() != data:
        raise RuntimeError('unexpected existing overlay settings')
    # Replacement inside overlayfs triggers copy-on-write. Never open the source for writing.
    temp = reg.with_name('system.reg.cgs-windowed')
    with temp.open('xb') as out:
        out.write(windowed(data))
    temp.replace(reg)
    print('F1 overlay windowed mode active', flush=True)
    os.execv(sys.argv[1], sys.argv[1:])


if __name__ == '__main__':
    main()
