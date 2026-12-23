#!/usr/bin/env python3
"""Rename the package in this repository.

Usage: python3 rename_package.py NEW_NAME

Renames the package, its interfaces package and their folders, and updates the
name everywhere it is used.  The changes are staged in git but not committed, so
you can review them or undo them.

.github/workflows/rename.yml runs this script in repositories that are made with
GitHub's "Use this template" button.
"""

import argparse
import re
import subprocess
import sys
import xml.etree.ElementTree as ElementTree
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INTERFACES = '_interfaces'

# Renames the package when a repository is made from the template, so it is removed
# once the package has a new name
WORKFLOW = '.github/workflows/rename.yml'

# The license describes the original template, and this script has no name to change
SKIP_FILES = {'LICENSE', Path(__file__).name, WORKFLOW}

# The package name is also a C++ namespace, so it can't be a C++ keyword
CPP_KEYWORDS = set('''
    alignas alignof and and_eq asm auto bitand bitor bool break case catch char
    char8_t char16_t char32_t class co_await co_return co_yield compl concept const
    const_cast consteval constexpr constinit continue decltype default delete do
    double dynamic_cast else enum explicit export extern false float for friend goto
    if inline int long mutable namespace new noexcept not not_eq nullptr operator or
    or_eq private protected public register reinterpret_cast requires return short
    signed sizeof static static_assert static_cast std struct switch template this
    thread_local throw true try typedef typeid typename union unsigned using virtual
    void volatile wchar_t while xor xor_eq
'''.split())


def git(*args):
    """Run git in this repository and return what it prints."""
    result = subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f'git {args[0]} failed: {result.stderr.strip()}')
    return result.stdout


def to_package_name(repository):
    """Turn a repository name, such as My-Robot.Driver, into my_robot_driver."""
    name = re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', repository)
    return re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_')


def find_packages():
    """Return the package.xml of each package in this repository, by package name."""
    files = sorted(ROOT.glob('*/package.xml'))
    return {ElementTree.parse(file).findtext('name').strip(): file for file in files}


def find_current_name(packages):
    """Return the name of the main package, ignoring its interfaces package."""
    names = [name for name in packages
             if not (name.endswith(INTERFACES) and name[:-len(INTERFACES)] in packages)]
    if len(names) != 1:
        sys.exit(f'Expected one main package, but found: {", ".join(names) or "none"}.\n'
                 'Use --from to say which one to rename.')
    return names[0]


def check_new_name(new, packages):
    """Exit with an explanation if the new name can't be used."""
    if not re.fullmatch(r'[a-z][a-z0-9]*(_[a-z0-9]+)*', new) or len(new) < 2:
        sys.exit(f'"{new}" is not a valid ROS package name.  Use at least two lower case '
                 'letters, digits and single underscores, starting with a letter.')
    if new in CPP_KEYWORDS:
        sys.exit(f'"{new}" can\'t be used, because it is reserved in C++.')
    if new.endswith(INTERFACES):
        sys.exit(f'Leave out "{INTERFACES}".  The interfaces package is renamed for you.')
    dependencies = {element.text.strip()
                    for file in packages.values()
                    for element in ElementTree.parse(file).getroot()
                    if element.tag.endswith('depend') and element.text}
    if new in dependencies:
        sys.exit(f'"{new}" can\'t be used, because this package depends on a package '
                 'with that name.')
    for name in (new, new + INTERFACES):
        if (ROOT / name).exists():
            sys.exit(f'There is already something called {name} in this repository.')


def replace_name(old, new):
    """Replace the name in every tracked text file, and return the changed files."""
    # Matches whole names only, and leaves web addresses alone
    pattern = re.compile(rf'https?://\S+|(?<!\w){re.escape(old)}(?=(?:{INTERFACES})?(?!\w))')
    changed = []
    for name in git('ls-files', '-z').split('\0'):
        path = ROOT / name
        if not name or name in SKIP_FILES or path.is_symlink() or not path.is_file():
            continue
        try:
            text = path.read_bytes().decode('utf-8')
        except UnicodeDecodeError:
            continue  # not a text file
        updated = pattern.sub(lambda match: new if match[0] == old else match[0], text)
        if updated != text:
            path.write_bytes(updated.encode('utf-8'))
            changed.append(name)
    return changed


def rename_folders(old, new):
    """Rename the package folders and the folder that holds the headers."""
    for source, target in ((old, new),
                           (old + INTERFACES, new + INTERFACES),
                           (f'{new}/include/{old}', f'{new}/include/{new}')):
        if (ROOT / source).is_dir():
            git('mv', source, target)


def main():
    parser = argparse.ArgumentParser(description='Rename the package in this repository.')
    parser.add_argument('new_name', help='the new package name, such as my_robot_driver')
    parser.add_argument('--from', dest='old_name', metavar='NAME',
                        help='the current name, if it can\'t be found automatically')
    parser.add_argument('--convert', action='store_true',
                        help='turn NEW_NAME into a valid package name first, so that '
                             'My-Robot becomes my_robot')
    args = parser.parse_args()

    if Path(git('rev-parse', '--show-toplevel').strip()).resolve() != ROOT:
        sys.exit('This script must be in the top folder of your git repository.')
    if git('status', '--porcelain'):
        sys.exit('You have uncommitted changes.  Commit them first, so that the rename '
                 'is easy to review and undo.')

    packages = find_packages()
    old = args.old_name or find_current_name(packages)
    new = to_package_name(args.new_name) if args.convert else args.new_name
    if old not in packages:
        sys.exit(f'There is no package called {old} in this repository.')
    if new == old:
        print(f'The package is already called {old}, so there is nothing to do.')
        return
    check_new_name(new, packages)

    changed = replace_name(old, new)
    rename_folders(old, new)
    (ROOT / WORKFLOW).unlink(missing_ok=True)
    git('add', '--all')

    print(f'Renamed {old} to {new}, and updated these files:')
    for name in changed:
        print(f'  {name}')
    print(f'''
Review the changes:  git diff --staged
Undo them:           git reset --hard

If you have already built {old}, also delete its folders from build/ and install/ in
your workspace.  Otherwise ROS will still find the old package.''')


if __name__ == '__main__':
    main()
