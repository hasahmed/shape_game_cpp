"""Run after make dist-zip-mac or dist-zip-linux, without a GL context."""

from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def check_distribution(work):
    platform = 'mac' if sys.platform == 'darwin' else 'linux'
    library = f'shapegame/platform/{platform}/shapegame.a'
    package = work / 'app'
    with zipfile.ZipFile(ROOT / 'zip-dist/shapegame.zip') as archive:
        archive.extract(library, package)
        archive.extract('shapegame/include/ShaderHandler.hpp', package)
        for ext in ('vert', 'frag'):
            name = 'shaders/default.' + ext
            path = archive.extract('shapegame/' + name, package)
            assert Path(path).read_bytes() == (ROOT / name).read_bytes()

    source = work / 'check.cpp'
    source.write_text('''
#include "ShaderHandler.hpp"
#include <iostream>
#include <stdexcept>
int main() {
    try {
        const auto shaders = shapegame::ShaderHandler::loadDefaults();
        std::cout << shaders.vertex << shaders.fragment;
    } catch (const std::runtime_error& error) {
        std::cerr << error.what();
        return 1;
    }
}
''')
    subprocess.run([
        'c++', '-std=c++17', '-Ishapegame/include', str(source), library, '-o', 'check',
    ], cwd=package, check=True)

    moved = package.rename(work / 'moved app')
    shaders = moved / 'shapegame/shaders'
    (shaders / 'default.vert').write_text('moved vertex')
    (shaders / 'default.frag').write_text('moved fragment')
    output = subprocess.check_output([moved / 'check'], cwd=work)
    assert output == b'moved vertexmoved fragment'

    # Simulate the repository layout used by make run.
    (moved / 'bin').mkdir()
    executable = (moved / 'check').rename(moved / 'bin/check')
    shaders = shaders.rename(moved / 'shaders')
    assert subprocess.check_output([executable], cwd=work) == output

    (shaders / 'default.frag').unlink()
    failure = subprocess.run([executable], cwd=work, capture_output=True)
    assert failure.returncode == 1 and b'default.frag' in failure.stderr


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        check_distribution(Path(tmp))
