import sys, numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB'); a = np.asarray(im).astype(int)
W = 300 if a.shape[1] >= 300 else a.shape[1]
# media rows: column 2 not near-white
col = a[:, 2, :]
rows = np.where(col.min(axis=1) < 235)[0]
rows = rows[(rows > 40) & (rows < 470)]
y0, y1 = rows.min(), rows.max()
# check width of media: find where media row is white beyond
mid = a[(y0+y1)//2, :400, :]
xs = np.where(mid.min(axis=1) < 250)[0]
mw = xs.max()+1 if len(xs) else W
band = a[y0:y1+1, :mw, :]
nonblack = np.where(band.max(axis=2).mean(axis=0) > 25)[0]
x0, x1 = nonblack.min(), nonblack.max()
out = im.crop((x0, y0, x1+1, y1+1))
out.save(dst)
print(dst, out.size, (x0,y0,x1,y1))
