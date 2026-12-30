"""Link a separate F1 map using read-only pinned diagnostic objects in the builder."""
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import sys

from tools.native_trust.layouts import header

BUILD = Path('/server/build-f1')
TC = Path('/server/src/map/ai/controllers/trust_controller.cpp')
TOOLS = Path(__file__).parent
OUT = Path('/out')


def build():
    source = TC.read_bytes()
    if hashlib.sha256(source).hexdigest() != 'bd7b8c7734a082faed3d20462d9326be4e2bbdfb76e69afe8db7a67991d86f46':
        sys.exit('expected the preserved F1 controller for 38d0a402')
    (OUT / 'layouts.inc').write_text('\n'.join(header()) + '\n')
    # Wrap only the movement block, leaving the recovery grid and combat dispatch intact.
    code = source.decode().replace('#include "f1_trace.h"', '#include "governed.h"')
    start = code.index('    const uint8          currentPartyPos', code.index('auto CTrustController::DoRoamTick'))
    end = code.index('    if (POwner->CanRest()', start)
    guard = '    if (!cgs::roam(*PMaster, *static_cast<CTrustEntity*>(POwner), m_Tick))\n    {\n'
    cpp = OUT / 'controller.cpp'
    cpp.write_text(code[:start] + guard + code[start:end] + '    }\n' + code[end:])
    commands = json.loads((BUILD / 'compile_commands.json').read_text())
    entry, = (c for c in commands if c['file'] == str(TC))
    flags = shlex.split(entry['command'])
    flags = flags[:flags.index('-o')] + ['-I', str(TOOLS), '-I', str(OUT), '-I', str(TC.parent)]
    obj = OUT / 'controller.o'
    subprocess.run([*flags, '-c', cpp, '-o', obj], cwd=BUILD, check=True)
    rule = (BUILD / 'build.ninja').read_text().split('build src/map/xi_map: ', 1)[1]
    libs = shlex.split(rule.split('  LINK_LIBRARIES = ', 1)[1].splitlines()[0])
    controller, = (o for o in libs if o.endswith('/trust_controller.cpp.o'))
    libs[libs.index(controller)] = obj
    main = 'src/map/CMakeFiles/xi_map.dir/main.cpp.o'
    with (OUT / 'link.rsp').open('w') as f:
        print(shlex.join([main, *map(str, libs)]), file=f)
    subprocess.run(['g++', '@/out/link.rsp', '-o', OUT / 'xi_map'], cwd=BUILD, check=True)


if __name__ == '__main__':
    build()
