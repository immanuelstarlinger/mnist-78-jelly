"""Check the size and hash of the Jelly program and rerun it on the 10,000 MNIST test images.

usage: python verify.py [--quick N] [--jobs N]
Downloads the Jelly interpreter (pinned commit) and the MNIST test set into ./cache on the first run. Needs only Python 3.8+; no packages.
"""
import argparse, gzip, hashlib, io, multiprocessing, os, sys, tarfile, urllib.request, warnings

PROGRAM, SIZE = "mnist78.jelly", 78
SHA256 = "07ff2633eda760d374cbfc4231dc7ea690982f1c5c0bc672c40e10eddace4a83"
EXPECTED = 9518                      # correct answers out of 10,000
COMMIT = "70c9fd93ab009c05dc396f8cc091f72b212fb188"
JELLY = "https://github.com/DennisMitchell/jellylanguage/archive/" + COMMIT + ".tar.gz"
MNIST = "https://storage.googleapis.com/cvdf-datasets/mnist/"
FILES = {"t10k-images-idx3-ubyte.gz": "9fb629c4189551a2d022fa330f9573f3",
         "t10k-labels-idx1-ubyte.gz": "ec29112dd5afa0611ce80d1b7f02629c"}
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")


def fetch(name, url):
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        with urllib.request.urlopen(url, timeout=90) as r:
            data = r.read()
        with open(path, "wb") as f:
            f.write(data)
    with open(path, "rb") as f:
        return f.read()


def prepare():
    os.makedirs(CACHE, exist_ok=True)
    target = os.path.join(CACHE, "jelly")
    if not os.path.isdir(target):
        os.makedirs(target)
        with tarfile.open(fileobj=io.BytesIO(fetch("jelly.tar.gz", JELLY))) as tar:
            for m in tar.getmembers():
                part = m.name.split("/")
                if m.isfile() and len(part) == 3 and part[1] == "jelly" and part[2].endswith(".py"):
                    text = tar.extractfile(m).read().decode("utf-8")
                    # Python 3.14 no longer allows None.__ne__ as a filter; same meaning, spelled out
                    text = text.replace("None.__ne__", "(lambda v: v is not None)")
                    with open(os.path.join(target, part[2]), "w", encoding="utf-8") as f:
                        f.write(text)
    for name, md5 in FILES.items():
        if hashlib.md5(fetch(name, MNIST + name)).hexdigest() != md5:
            raise SystemExit(name + " is not the original MNIST file")


def start():
    """Read the program like the leaderboard's checker does: the pilcrow separates lines."""
    global CHAIN, INTERPRETER, PIXELS
    warnings.filterwarnings("ignore")
    sys.path.insert(0, CACHE)
    from jelly import interpreter as INTERPRETER
    with open(os.path.join(HERE, PROGRAM), "rb") as f:
        code = "".join(INTERPRETER.code_page[b] for b in f.read()).replace("\u00b6", "\n")
    CHAIN = INTERPRETER.parse_code(code)[-1]
    PIXELS = gzip.decompress(fetch("t10k-images-idx3-ubyte.gz", ""))[16:]


def answer(i):
    p = PIXELS[784 * i:784 * (i + 1)]
    value = INTERPRETER.variadic_chain(CHAIN, [[list(p[28 * r:28 * r + 28]) for r in range(28)]])
    while isinstance(value, list):
        if len(value) != 1:
            return -1
        value = value[0]
    return int(value)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", type=int, default=10000, metavar="N", help="only the first N test images")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    args = ap.parse_args()
    with open(os.path.join(HERE, PROGRAM), "rb") as f:
        raw = f.read()
    print(PROGRAM, len(raw), "bytes, sha256", hashlib.sha256(raw).hexdigest())
    if len(raw) != SIZE or hashlib.sha256(raw).hexdigest() != SHA256:
        raise SystemExit("this is not the original file")
    prepare()
    labels = gzip.decompress(fetch("t10k-labels-idx1-ubyte.gz", ""))[8:]
    n = max(1, min(args.quick, 10000))
    with multiprocessing.Pool(args.jobs, start) as pool:
        right = 0
        for i, a in enumerate(pool.imap(answer, range(n), chunksize=25)):
            right += a == labels[i]
            if (i + 1) % 1000 == 0:
                print(i + 1, "images,", right, "correct", flush=True)
    print("MNIST test: %d of %d = %.2f%%" % (right, n, 100 * right / n))
    if n == 10000 and right != EXPECTED:
        raise SystemExit("expected %d correct answers" % EXPECTED)
