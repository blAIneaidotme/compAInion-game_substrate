"""Export pinned CPM dependencies from the local PSMS cache into a fresh build clone."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess


def stage(tree, cache):
    source = '\n'.join((tree / f).read_text() for f in ('ext/CMakeLists.txt', 'src/test/CMakeLists.txt'))
    packages = re.findall(
        r'CPMAddPackage\(\s+NAME (\S+)\s+(?:VERSION [^\n]+\s+)?GITHUB_REPOSITORY (\S+)\s+GIT_TAG (\S+)',
        source)
    if len(packages) != 22:
        raise ValueError('unexpected pinned dependency list')
    bootstrap = 'cpm/CPM_0.40.2.cmake'
    contents = (cache / bootstrap).read_bytes()
    if hashlib.sha256(contents).hexdigest() != 'c8cdc32c03816538ce22781ed72964dc864b2a34a310d3b7104812a5ca2d835d':
        raise ValueError('CPM bootstrap differs from cmake/project/CPM.cmake')
    root = tree / 'build-local'
    root.mkdir()
    cpm = tree / '.cpm-cache' / bootstrap
    cpm.parent.mkdir(parents=True, exist_ok=True)
    with cpm.open('xb') as output:
        output.write(contents)
    with (root / 'pins.cmake').open('x') as config:
        for name, repo, pin in packages:
            src, = (p for p in (cache / name.lower()).iterdir() if p.is_dir())
            rev = subprocess.check_output(['git', '-C', src, 'rev-parse', '--verify', pin + '^{commit}'],
                                          text=True).strip()
            dest = root / name
            dest.mkdir()
            with subprocess.Popen(['git', '-C', src, 'archive', rev], stdout=subprocess.PIPE) as proc:
                subprocess.run(['tar', 'xf', '-', '-C', dest], stdin=proc.stdout, check=True)
                if proc.wait():
                    raise RuntimeError(f'git archive failed for {name}')
            print(name, repo, pin, rev, flush=True)
            print(f'set(CPM_{name}_SOURCE "/server/build-local/{name}" CACHE PATH "Pinned source")', file=config)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tree', type=Path, help='fresh isolated clone mounted as /server in the builder')
    parser.add_argument('cache', type=Path, help='read-only PSMS dependency cache')
    args = parser.parse_args()
    stage(args.tree, args.cache)
