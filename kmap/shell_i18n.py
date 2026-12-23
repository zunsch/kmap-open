"""English version of the page shell.

data/shell_en.json holds, for each shell file, an ordered list of exact replacements (Chinese -> English).
They were recorded from the author's translated site and contain only text that is part of the shell itself.
The text hooks' generic wording is translated separately in shell/txd.en.json.
to_en() raises if any visible Chinese is left, so a change to the shell can never ship half-translated.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
_T = json.load(open(os.path.join(HERE, 'data', 'shell_en.json'), encoding='utf-8'))
# internal values the code compares against (never shown as they are; the page maps them to labels)
KEEP = re.compile(r'''\.vd\.st-(稳|弱|过时)|'(做过|相邻|没碰过|复发|开新|组合|远期|隐藏|梦想|身体|艺术|其他技能|系统化冲动|无|稳|弱|过时|追底层|追底层的人|一致|张力|待定)'|\b(稳|弱|过时|无):|"梦想"''')
CJK = re.compile(r'[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]')


def to_en(name, text):
    for a, b in _T.get(name, []):
        text = text.replace(a, b)
    left = [m.group(0) for m in re.finditer(r'.{0,30}[\u4e00-\u9fff]+.{0,30}', KEEP.sub('', text))]
    if left:
        raise ValueError(f'{name}: untranslated text left, e.g. {left[:3]}')
    return text
