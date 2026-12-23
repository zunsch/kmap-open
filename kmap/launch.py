"""Start the desktop app by double-clicking kmap.pyw. The first time it asks for the data folder and remembers it."""
import json, os, sys

REMEMBER = os.path.join(os.path.expanduser('~'), '.kmap.json')


def is_data(d): return bool(d) and any(os.path.exists(os.path.join(d, l, 'kd.json')) for l in ('zh', 'en'))


def find(root, ask, argv=()):
    """The data folder: the one named on the command line, `mydata` beside the program, the remembered one, or the answer."""
    old = None
    if os.path.exists(REMEMBER):
        try:
            with open(REMEMBER, encoding='utf-8') as f: old = json.load(f).get('data')
        except (ValueError, OSError, AttributeError): pass
    for d in (*argv, os.path.join(root, 'mydata'), os.path.join(os.path.dirname(root), 'mydata'), old):
        if is_data(d): return d
    d = ask()
    if is_data(d):
        with open(REMEMBER, 'w', encoding='utf-8') as f: json.dump(dict(data=d), f)
        return d
    return None


def main(root):
    if sys.stdout is None: sys.stdout = sys.stderr = open(os.devnull, 'w')      # pythonw has no console
    zh = (__import__('locale').getlocale()[0] or '').lower().startswith(('zh', 'chinese'))

    def say(t):
        try:
            import tkinter, tkinter.messagebox as m
            r = tkinter.Tk(); r.withdraw(); m.showerror('kmap', t); r.destroy()
        except Exception: print(t, file=sys.stderr)

    def ask():
        import tkinter, tkinter.filedialog as f
        r = tkinter.Tk(); r.withdraw(); d = f.askdirectory(title='选择你的数据文件夹（里面有 zh 或 en）' if zh else 'Choose your data folder (it holds zh or en)'); r.destroy()
        return d
    try:
        from . import app
        d = find(root, ask, sys.argv[1:2])
        if not d: return say('这个文件夹里没有 kmap 的数据（docs/DATA.md）。' if zh else 'There is no kmap data in that folder (docs/DATA.md).')
        app.serve(d)
    except Exception as e: say(('打不开：' if zh else 'Could not start: ') + str(e))
