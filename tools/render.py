import sys, pymupdf
src, outpfx, dpi = sys.argv[1], sys.argv[2], int(sys.argv[3])
pages = [int(p) for p in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
doc = pymupdf.open(src)
for i, page in enumerate(doc, 1):
    if pages and i not in pages: continue
    pix = page.get_pixmap(dpi=dpi)
    fn = f"{outpfx}_p{i}.png"; pix.save(fn); print(fn, pix.width, pix.height)
