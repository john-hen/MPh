"""Builds the documentation locally."""

from __future__ import annotations

from ast       import ClassDef, FunctionDef, get_docstring, parse
from pathlib   import Path
from subprocess import run


root = Path(__file__).parent.parent

# Objects listed in the summary tables on the API chapter's start page,
# which the build script below (re)generates from their doc-strings.
public   = ['start', 'config', 'Client', 'Server', 'Model', 'Node',
            'tree', 'inspect']
internal = ['discovery']


def summary(name: str) -> str:
    """Returns the one-line doc-string summary of the object `name`."""
    doc = None
    modules = {path.stem: path for path in (root/'mph').glob('*.py')}
    if name in modules:
        # (Note that we may not check `path.exists()` as the file system
        # may be case-insensitive, whereas module names are not.)
        text = modules[name].read_text(encoding='utf-8-sig')
        doc = get_docstring(parse(text))
    else:
        for path in sorted((root/'mph').glob('*.py')):
            tree = parse(path.read_text(encoding='utf-8-sig'))
            for node in tree.body:
                if isinstance(node, ClassDef | FunctionDef) \
                        and node.name == name:
                    doc = get_docstring(node)
            if doc:
                break
    if not doc:
        error = f'Could not find doc-string of documented object "{name}".'
        raise RuntimeError(error)
    return doc.strip().splitlines()[0]


def table(names: list[str]) -> str:
    """Returns the summary table for the objects `names`, in Markdown."""
    rows = (f'| [`{name}`][mph.{name}] | {summary(name)} |'
            for name in names)
    return '\n'.join(['|     |             |', '| --- | ----------- |', *rows])


def generate_summary_tables() -> None:
    """(Re)generates the summary tables on the API chapter's start page."""
    page = root/'docs'/'api.md'
    text = page.read_text(encoding='utf-8-sig')
    for (kind, names) in [('public', public), ('internal', internal)]:
        begin = f'<!-- begin-summary: {kind} -->'
        end   = '<!-- end-summary -->'
        (before, rest) = text.split(begin, maxsplit=1)
        ( _,    after) = rest.split(end,   maxsplit=1)
        text = f'{before}{begin}\n{table(names)}\n{end}{after}'
    page.write_text('\ufeff' + text, encoding='utf-8')


generate_summary_tables()

process = run(['zensical', 'build', '--strict'], cwd=root)
if process.returncode:
    raise RuntimeError('Error while rendering documentation.')
