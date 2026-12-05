import sys
src, out, js = sys.argv[1], sys.argv[2], open(sys.argv[3]).read()
h = open(src).read()
i = h.rfind('</body>')
open(out, 'w').write(h[:i] + '<script>' + js + '</script>' + h[i:])
