"""Small read-only CPU renderer for local, trusted vector JSON/TGS inputs on macOS arm64."""
import ctypes as c
import gzip, json, hashlib
from pathlib import Path
from PIL import Image
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
P, Z, I, F, S = c.c_void_p, c.c_size_t, c.c_uint32, c.c_float, c.c_char_p


def api(lib, name, result, *args):
    fn = getattr(lib, name)
    fn.argtypes, fn.restype = list(args), result
    return fn


def load(source):
    if isinstance(source, dict):
        return json.dumps(source, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()
    raw = source if isinstance(source, bytes) else Path(source).read_bytes()
    return gzip.decompress(raw) if raw.startswith(b'\x1f\x8b') else raw


class Player:
    """Return premultiplied RGBA8, for like-for-like comparisons including semitransparency."""
    def __init__(self, source, engine='tlottie'):
        self.raw = load(source)
        self.engine = engine
        self.lib = dll = c.CDLL(str(HERE/('lib'+engine+'.dylib')))
        if engine == 'tlottie':
            self.free = api(dll, 'tlottie_drop', None, P)
            self.render = api(dll, 'tlottie_render', c.c_int, P, F, I, I, P, Z, I)
            total = api(dll, 'tlottie_frame_count', I, P)
            fps = api(dll, 'tlottie_frame_rate', F, P)
            self.obj = api(dll, 'tlottie_new', P, S, Z)(self.raw, len(self.raw))
        elif engine == 'rlottie':
            self.free = api(dll, 'lottie_animation_destroy', None, P)
            self.render = api(dll, 'lottie_animation_render', None, P, Z, P, Z, Z, Z)
            total = api(dll, 'lottie_animation_get_totalframe', Z, P)
            fps = api(dll, 'lottie_animation_get_framerate', c.c_double, P)
            self.obj = api(dll, 'lottie_animation_from_data', P, S, S, S)(self.raw, hashlib.sha256(self.raw).hexdigest().encode(), b'')
        else:
            raise ValueError(engine)
        if not self.obj:
            raise ValueError(engine+' rejected the JSON')
        self.frames, self.fps = total(self.obj), fps(self.obj)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        if self.obj:
            self.free(self.obj)
            self.obj = None

    def pixels(self, frame, size=512):
        assert self.obj and 0 <= frame < self.frames and 1 <= size <= 4096
        rgba = np.zeros((size, size, 4), dtype=np.uint8)
        if self.engine == 'tlottie':
            status = self.render(self.obj, frame, size, size, rgba.ctypes.data, size*size, 1)
            if status:
                raise ValueError('tlottie status '+str(status))
        else:
            self.render(self.obj, frame, rgba.ctypes.data, size, size, size*4)
            rgba[:, :, [0, 2]] = rgba[:, :, [2, 0]]
        return rgba

    def still(self, frame, size=512):
        return straight(self.pixels(frame, size))


def straight(premultiplied):
    n = len(premultiplied)
    return Image.frombytes('RGBa', (n,n), premultiplied.tobytes()).convert('RGBA')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--frame', type=int, default=0)
    parser.add_argument('--engine', choices=['rlottie', 'tlottie'], default='tlottie')
    parser.add_argument('--size', type=int, default=512)
    args = parser.parse_args()
    with Player(args.input, args.engine) as p:
        print(args.engine, p.frames, p.fps)
        p.still(args.frame, args.size).save(args.output)
