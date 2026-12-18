import sys, re
# print compact table from .lis '.print ac' blocks: bode.py file.lis
txt = open(sys.argv[1], errors='replace').read()
blocks = re.findall(r'\nx\n(.*?)\ny\n', txt, re.S)
for b in blocks[:int(sys.argv[2]) if len(sys.argv)>2 else 1]:
    lines = [l for l in b.split('\n') if l.strip()]
    print(lines[0]); print(lines[1])
    for l in lines[2:]:
        print(l)
