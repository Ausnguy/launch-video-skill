"""List or extract single files from a huge remote zip (e.g. the multi-GB Sonniss GDC bundles) with HTTP range requests,
so you download a few MB instead of the whole archive.

Usage:  python zip_member.py list    <zip-url-or-path> [filter-substring]
        python zip_member.py extract <zip-url-or-path> <member-substring> <outdir>   (every member whose path contains it)
Some hosts refuse scripted range requests (Sonniss answered 403 in Dec 2026). Then download the bundle part in a browser,
as the host intends, and run the same commands on the local .zip. Do not spoof headers to get around a refusal.
Treat downloads as untrusted data: this writes files only into <outdir> and never runs anything from them.
Check the source's license first (Sonniss GDC EULA: royalty-free commercial use inside your project, no redistribution
of the raw files, no AI training).
"""
import io, sys, pathlib, urllib.request, zipfile

class HttpFile(io.RawIOBase):
    def __init__(self, url):
        self.url, self.pos = url, 0
        # some hosts refuse HEAD; a one-byte ranged GET returns the total size in Content-Range
        req = urllib.request.Request(url, headers={"Range": "bytes=0-0", "User-Agent": "launch-video-skill/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            cr = r.headers.get("Content-Range")
            if r.status != 206 or not cr:
                sys.exit("server does not support range requests")
            self.size = int(cr.split("/")[-1])
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos
    def read(self, n=-1):
        if n < 0: n = self.size - self.pos
        if n == 0 or self.pos >= self.size: return b""
        end = min(self.size, self.pos + n) - 1
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{end}", "User-Agent": "launch-video-skill/1.0"})
        with urllib.request.urlopen(req, timeout=120) as r: data = r.read()
        self.pos += len(data); return data
    def readinto(self, b):
        data = self.read(len(b)); b[:len(data)] = data; return len(data)

cmd, url = sys.argv[1], sys.argv[2]
src = io.BufferedReader(HttpFile(url), buffer_size=1 << 20) if url.startswith(("http://", "https://")) else url
z = zipfile.ZipFile(src)
names = [i for i in z.infolist() if not i.is_dir()]
if cmd == "list":
    filt = sys.argv[3].lower() if len(sys.argv) > 3 else ""
    for i in names:
        if filt in i.filename.lower(): print(f"{i.file_size / 1e6:7.2f} MB  {i.filename}")
elif cmd == "extract":
    sub, out = sys.argv[3].lower(), pathlib.Path(sys.argv[4]); out.mkdir(parents=True, exist_ok=True)
    for i in names:
        if sub in i.filename.lower():
            target = out / pathlib.Path(i.filename).name          # flatten: never write outside outdir
            target.write_bytes(z.read(i)); print("extracted", target.name, f"{i.file_size / 1e6:.2f} MB")
