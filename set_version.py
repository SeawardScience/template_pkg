#!/usr/bin/env python3
"""Set or check the version number of this repository.

Usage:
  python3 set_version.py                  show the version
  python3 set_version.py 1.2.0            change the version everywhere
  python3 set_version.py --check          check that every file has the same version
  python3 set_version.py --check v1.2.0   also check that a git tag matches

The version in the main package's package.xml is the one that counts.  The build and
the documentation read it from there.  The other files are kept in step with it.
"""

import argparse
import datetime
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CITATION = ROOT / 'CITATION.cff'

# Package versions are plain semantic versions: ROS doesn't allow suffixes like -beta
VERSION = r'(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)'

# Each pattern has the text before the value, the value, and the text after it
PACKAGE_XML_VERSION = re.compile(r'(<version\b[^>]*>\s*)([^<\s]*)(\s*</version>)')
CITATION_VERSION = re.compile(r'^(version:[ \t]*["\']?)([^"\'\s]*)(.*)$', re.MULTILINE)
CITATION_DATE = re.compile(r'^(date-released:[ \t]*["\']?)([^"\'\s]*)(.*)$', re.MULTILINE)


def version_files():
    """Return each file that has a version and its pattern, with the main package first."""
    packages = {file.parent.name: file for file in ROOT.glob('*/package.xml')}
    if not packages:
        sys.exit('There are no packages in this repository.')

    def is_interfaces(name):
        return name.endswith('_interfaces') and name[:-len('_interfaces')] in packages

    names = sorted(packages, key=lambda name: (is_interfaces(name), name))
    files = [(packages[name], PACKAGE_XML_VERSION) for name in names]
    if CITATION.exists():
        files.append((CITATION, CITATION_VERSION))
    return files


def read_version(file, pattern):
    match = pattern.search(file.read_text(encoding='utf-8'))
    if not match:
        sys.exit(f'There is no version in {file.relative_to(ROOT)}.')
    return match[2]


def write_value(file, pattern, value):
    text = file.read_text(encoding='utf-8')
    file.write_text(pattern.sub(lambda match: match[1] + value + match[3], text, count=1),
                    encoding='utf-8')


def check(files, tag):
    """Exit with an explanation if the versions, or the git tag, don't match."""
    main_file, expected = files[0][0].relative_to(ROOT), read_version(*files[0])
    problems = []
    if not re.fullmatch(VERSION, expected):
        problems.append(f'{main_file} has "{expected}", which is not a version like 1.2.0.')
    for file, pattern in files[1:]:
        version = read_version(file, pattern)
        if version != expected:
            problems.append(f'{file.relative_to(ROOT)} has version {version}, '
                            f'but {main_file} has {expected}.')
    if problems:
        problems.append(f'To fix this, run: python3 set_version.py {expected}')
    if tag and tag != f'v{expected}':
        problems.append(f'The tag is {tag}, but it should be v{expected} to match {main_file}.')
    if problems:
        sys.exit('\n'.join(problems))
    print(f'Every version is {expected}.')


def set_version(files, version):
    if not re.fullmatch(VERSION, version):
        sys.exit(f'"{version}" is not a version that ROS accepts.  Use three numbers, such '
                 'as 1.2.0, without a "v" or a suffix.')
    for file, pattern in files:
        read_version(file, pattern)  # stop before changing anything if one is missing
    for file, pattern in files:
        write_value(file, pattern, version)
    if CITATION.exists():
        write_value(CITATION, CITATION_DATE, datetime.date.today().isoformat())

    names = ' '.join(str(file.relative_to(ROOT)) for file, _ in files)
    print(f'''The version is now {version}.  To release it:

  git add {names}
  git commit --message "Release {version}"
  git tag v{version}
  git push origin HEAD v{version}''')


def main():
    parser = argparse.ArgumentParser(
        description='Set or check the version number of this repository.  Without '
                    'arguments, show it.')
    parser.add_argument('version', nargs='?', help='the new version, such as 1.2.0')
    parser.add_argument('--check', nargs='?', const='', metavar='TAG',
                        help='check that every file has the same version, and that TAG '
                             'matches it if you give one')
    args = parser.parse_args()
    if args.version and args.check is not None:
        parser.error('use either a new version or --check')

    files = version_files()
    if args.check is not None:
        check(files, args.check)
    elif args.version:
        set_version(files, args.version)
    else:
        print(read_version(*files[0]))


if __name__ == '__main__':
    main()
