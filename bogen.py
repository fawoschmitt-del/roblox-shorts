"""Kontaktbogen: -- ziel.png spalten breite bild1 bild2 ..."""
import bpy, sys, os, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; out, n, W = a[0], int(a[1]), int(a[2]); T = []
for p in a[3:]:
    i = bpy.data.images.load(os.path.abspath(p)); w, h = i.size; x = np.array(i.pixels[:], np.float32).reshape(h, w, 4)[::-1]; H = int(W * h / w)
    f = max(1, w // W); x = x[:h // f * f, :w // f * f].reshape(h // f, f, w // f, f, 4).mean((1, 3)); T.append(x[(np.arange(H) * x.shape[0] / H).astype(int)][:, (np.arange(W) * x.shape[1] / W).astype(int)]); bpy.data.images.remove(i)
while len(T) % n: T.append(np.ones_like(T[0]))
T = [np.pad(t, ((4, 4), (4, 4), (0, 0)), constant_values=1) for t in T]
S = np.vstack([np.hstack(T[k:k + n]) for k in range(0, len(T), n)])[::-1]
i = bpy.data.images.new('s', S.shape[1], S.shape[0]); i.pixels = S.ravel(); i.filepath_raw = out; i.file_format = 'PNG'; i.save(); print('FERTIG')
