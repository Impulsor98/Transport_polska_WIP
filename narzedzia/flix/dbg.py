s=open('b2.py').read().replace("# rozkład\nv=C","print('DBG',[k for k in want if f'{k[0]},{k[1]}' not in far][:5],len(want),len(geo),len(far),base)\n# rozkład\nv=C")
exec(compile(s,'x','exec'))
