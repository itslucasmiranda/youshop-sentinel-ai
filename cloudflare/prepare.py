"""Build the isolated browser demo from a clean Sentinel checkout."""
import hashlib
import io
import json
from pathlib import Path
import shutil
from urllib.request import urlopen
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parent
repo = root.parent
dist = root / "dist"
dist.mkdir(exist_ok=True)
runtime = dist / "runtime"
runtime.mkdir(exist_ok=True)
cdn = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/"


def download(url):
    with urlopen(url, timeout=120) as response:
        return response.read()


def save_runtime(name, checksum=None):
    target = runtime / name
    if target.exists() and checksum and hashlib.sha256(target.read_bytes()).hexdigest() == checksum:
        return
    content = download(cdn + name)
    if checksum and hashlib.sha256(content).hexdigest() != checksum:
        raise ValueError(name)
    target.write_bytes(content)


for name in ["pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"]:
    save_runtime(name)
packages = json.loads((runtime / "pyodide-lock.json").read_bytes())["packages"]
pending = ["sqlite3", "pydantic", "anyio", "idna", "ssl"]
seen = set()
while pending:
    key = pending.pop().replace("_", "-")
    if key in seen:
        continue
    seen.add(key)
    package = packages[key]
    save_runtime(package["file_name"], package["sha256"])
    pending.extend(package["depends"])

with ZipFile(dist / "sentinel.zip", "w", ZIP_DEFLATED) as bundle:
    for source in sorted((repo / "src/sentinel").glob("*.py")):
        bundle.write(source, "sentinel/" + source.name)
    bundle.write(repo / "LICENSE", "sentinel/LICENSE")
    for name, version in [("fastapi", "0.115.14"), ("starlette", "0.46.2")]:
        metadata = json.loads(download(f"https://pypi.org/pypi/{name}/{version}/json"))
        wheel = next(item for item in metadata["urls"] if item["filename"].endswith("py3-none-any.whl"))
        content = download(wheel["url"])
        if hashlib.sha256(content).hexdigest() != wheel["digests"]["sha256"]:
            raise ValueError(wheel["filename"])
        with ZipFile(io.BytesIO(content)) as archive:
            for item in archive.namelist():
                bundle.writestr(item, archive.read(item))

shutil.copytree(repo / "src/sentinel/static", dist / "static", dirs_exist_ok=True)
shutil.copytree(root / "public", dist, dirs_exist_ok=True)
html = (dist / "static/index.html").read_text(encoding="utf8")
html = html.replace('<html lang="pt-BR">', '<html lang="pt-BR" data-runtime="browser">')
html = html.replace('<div id="app"></div>', '<div id="app"><main><h1>Sentinel</h1><p role="status" id="boot">Carregando a demonstração…</p></main></div>')
html = html.replace('<script defer src="/static/console.js?v=sentinel-brand"></script>', '<script defer src="/demo.js"></script>')
(dist / "index.html").write_text(html, encoding="utf8")
