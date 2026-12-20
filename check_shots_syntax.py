import glob, re

for f in sorted(glob.glob('openfilm_nightguard_map/shots/*.html')):
    with open(f, encoding='utf-8') as fp:
        lines = fp.readlines()
    for idx, l in enumerate(lines, 1):
        if "ctx.fillText(" in l:
            # Check for syntax errors like '... ' ...'
            stripped = l.strip()
            # If line has single quotes, check if there are 3 or odd number of single quotes
            sq_count = stripped.count("'")
            if sq_count % 2 != 0:
                print(f"Syntax issue in {f}:{idx} -> {stripped}")
