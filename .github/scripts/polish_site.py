#!/usr/bin/env python3
"""Apply shared ClickCabinet UX, design and cleanup patches to the built site."""
from __future__ import annotations
import re
import shutil
import sys
from pathlib import Path

MARKER = "<!-- clickcabinet-shared-ui -->"
BASE = "/UnderKB/"

def replace_required(source: str, old: str, new: str, label: str) -> str:
    if old not in source:
        raise RuntimeError(f"Expected {label} pattern was not found; refusing a partial patch.")
    return source.replace(old, new, 1)

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: polish_site.py SITE_DIRECTORY", file=sys.stderr)
        return 2
    root = Path(sys.argv[1])
    if not (root / "index.html").is_file():
        raise RuntimeError("Site root does not contain index.html.")

    # Correct a download extension mismatch in the original image-compressor module.
    app = root / "app.js"
    if app.is_file():
        source = app.read_text(encoding="utf-8")
        source = replace_required(
            source,
            "const extension = item.result.type === 'image/jpeg' ? 'jpg' : 'webp';",
            "const extension = item.result.type === 'image/jpeg' ? 'jpg' : item.result.type === 'image/png' ? 'png' : 'webp';",
            "image-compressor output extension"
        )
        app.write_text(source, encoding="utf-8")

    # Harden the original PDF helper loader so a failed CDN request can be retried.
    old_tool = root / "tool.js"
    if old_tool.is_file():
        source = old_tool.read_text(encoding="utf-8")
        source = replace_required(
            source,
            "s.onerror=()=>reject(new Error('Could not load the helper library. Check your internet connection and try again.'));",
            "s.onerror=()=>{s.remove();reject(new Error('Could not load the helper library. Check your internet connection and try again.'));};",
            "legacy helper-script retry handling"
        )
        source = replace_required(
            source,
            "file.addEventListener('change',()=>{clearDownload();hideStatus();const f=file.files?.[0];if(!f)return;",
            "file.addEventListener('change',()=>{clearDownload();hideStatus();image=null;preview.hidden=true;go.disabled=true;if(objectUrl){URL.revokeObjectURL(objectUrl);objectUrl=null;}const f=file.files?.[0];if(!f)return;",
            "stale image preview reset"
        )
        source = replace_required(
            source,
            "const name=(file.files[0].name.replace(/\\.[^.]+$/,'')||'image')+'-'+tool.replace('image-','')+'.'+ext(format);",
            "const name=(file.files[0].name.replace(/\\.[^.]+$/,'')||'image')+'-'+tool.replace('image-','')+'.'+ext(blob.type);",
            "actual image output extension"
        )
        source = replace_required(
            source,
            "if(tool==='qr-code-generator'){\n $('make-qr').addEventListener('click',async()=>{try{const value=",
            "if(tool==='qr-code-generator'){\n $('make-qr').addEventListener('click',async()=>{const canvas=$('qr-canvas'),download=$('download-qr');canvas.hidden=true;download.hidden=true;download.removeAttribute('href');try{const value=",
            "stale QR output reset"
        )
        source = replace_required(
            source,
            "const QR=await loadScript('https://cdn.jsdelivr.net/npm/qrcode@1.5.4/build/qrcode.min.js','QRCode');const canvas=$('qr-canvas'),size=",
            "const QR=await loadScript('https://cdn.jsdelivr.net/npm/qrcode@1.5.4/build/qrcode.min.js','QRCode');const size=",
            "QR canvas binding reuse"
        )
        source = replace_required(
            source,
            "const dl=$('download-qr');dl.href=canvas.toDataURL('image/png');dl.hidden=false;",
            "download.href=canvas.toDataURL('image/png');download.hidden=false;",
            "QR download binding reuse"
        )
        old_tool.write_text(source, encoding="utf-8")

    # Harden the newer tool module: retryable script loading, failed-image URL cleanup,
    # duplicate SHA display prevention and PDF preview URL cleanup.
    new_tool = root / "assets" / "tool.js"
    if new_tool.is_file():
        source = new_tool.read_text(encoding="utf-8")
        source = replace_required(
            source,
            "const script=url=>new Promise((ok,no)=>{let old=[...document.scripts].find(x=>x.src===url);if(old){if(old.dataset.ready)return ok();old.addEventListener('load',ok,{once:true});old.addEventListener('error',()=>no(Error('Could not load the library. Check your connection.')),{once:true});return}let s=document.createElement('script');s.src=url;s.onload=()=>{s.dataset.ready='1';ok()};s.onerror=()=>no(Error('Could not load the library. Check your connection.'));document.head.append(s)});",
            "const scriptPromises=new Map();const script=url=>{if(scriptPromises.has(url))return scriptPromises.get(url);const promise=new Promise((ok,no)=>{let old=[...document.scripts].find(x=>x.src===url);if(old&&old.dataset.ready==='1')return ok();let s=old||document.createElement('script');s.async=true;s.onload=()=>{s.dataset.ready='1';ok()};s.onerror=()=>{scriptPromises.delete(url);s.remove();no(Error('Could not load the library. Check your connection.'))};if(!old){s.src=url;document.head.append(s)}});scriptPromises.set(url,promise);return promise};",
            "new tool helper-script loader"
        )
        source = replace_required(
            source,
            "i.onload=()=>ok({i,u});i.onerror=()=>no(Error('This image format could not be opened.'));",
            "i.onload=()=>ok({i,u});i.onerror=()=>{URL.revokeObjectURL(u);no(Error('This image format could not be opened.'))};",
            "image preview URL cleanup"
        )
        source = replace_required(
            source,
            "let d=await crypto.subtle.digest('SHA-256',await f.arrayBuffer()),hex=",
            "$('info').querySelectorAll('[data-sha256-result]').forEach(n=>n.remove());let d=await crypto.subtle.digest('SHA-256',await f.arrayBuffer()),hex=",
            "duplicate checksum cleanup"
        )
        source = replace_required(
            source,
            "p.textContent='SHA-256: '+hex;",
            "p.dataset.sha256Result='true';p.textContent='SHA-256: '+hex;",
            "checksum result marker"
        )
        source = replace_required(
            source,
            "$('list').innerHTML='';await script('https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js');",
            "$('list').querySelectorAll('a[data-object-url]').forEach(a=>URL.revokeObjectURL(a.dataset.objectUrl));$('list').replaceChildren();await script('https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js');",
            "PDF image preview cleanup"
        )
        source = replace_required(
            source,
            "a.href=u;a.download='page-'+n+'.png';a.textContent=",
            "a.href=u;a.dataset.objectUrl=u;a.download='page-'+n+'.png';a.textContent=",
            "PDF image download URL tracking"
        )
        new_tool.write_text(source, encoding="utf-8")

    repository_root = Path(__file__).resolve().parents[2]
    source_css = repository_root / "assets" / "cabinet.css"
    source_js = repository_root / "assets" / "cabinet.js"
    if not source_css.is_file() or not source_js.is_file():
        raise RuntimeError("Shared UI source assets are missing from the repository.")
    css_path = root / "assets" / "cabinet.css"
    js_path = root / "assets" / "cabinet.js"
    css_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_css, css_path)
    shutil.copy2(source_js, js_path)

    source_mark = repository_root / "assets" / "brand-mark.svg"
    source_icons = repository_root / "assets" / "tool-icons.svg"
    if not source_mark.is_file() or not source_icons.is_file():
        raise RuntimeError("Brand mark or tool icon sprite is missing from the repository.")
    shutil.copy2(source_mark, root / "assets" / "brand-mark.svg")
    shutil.copy2(source_icons, root / "assets" / "tool-icons.svg")
    shutil.copy2(source_mark, root / "favicon.svg")
    shutil.copy2(source_mark, root / "assets" / "favicon.svg")

    pages = list(root.rglob("*.html"))
    changed = 0
    for page in pages:
        source = page.read_text(encoding="utf-8")
        # These were accidentally inserted as two visible characters instead of line breaks.
        source = source.replace(r"\n", "\n")
        if page.name == "404.html":
            if 'name="description"' not in source.lower() and "name='description'" not in source.lower():
                source = source.replace("</head>", '<meta name="description" content="The page you requested could not be found. Browse the ClickCabinet tools directory."></head>', 1)
            if 'name="robots"' not in source.lower() and "name='robots'" not in source.lower():
                source = source.replace("</head>", '<meta name="robots" content="noindex,follow"></head>', 1)
        if page.relative_to(root).as_posix() == "privacy/index.html":
            privacy_note = "<p>Saved and recently used tool shortcuts are stored in this browser only. They are not uploaded to ClickCabinet and can be cleared by removing this site's browser storage.</p>"
            if privacy_note not in source:
                source = source.replace("</main>", privacy_note + "</main>", 1)

        if MARKER not in source:
            css_href = Path(__import__("os").path.relpath(css_path, page.parent)).as_posix()
            js_src = Path(__import__("os").path.relpath(js_path, page.parent)).as_posix()
            css_tag = f'<link rel="stylesheet" href="{css_href}">'
            js_tag = f'<script defer src="{js_src}"></script>'
            head = re.search(r"</head\s*>", source, flags=re.IGNORECASE)
            body = re.search(r"</body\s*>", source, flags=re.IGNORECASE)
            if not head or not body:
                print(f"Skipping page without head/body: {page.relative_to(root)}")
                continue
            source = source[:head.start()] + css_tag + "\n" + source[head.start():]
            body = re.search(r"</body\s*>", source, flags=re.IGNORECASE)
            source = source[:body.start()] + js_tag + "\n" + source[body.start():]
            source = source.replace("</head>", MARKER + "\n</head>", 1)
            changed += 1
        page.write_text(source, encoding="utf-8")

    if changed != len(pages):
        raise RuntimeError(f"Expected to patch {len(pages)} HTML pages, patched {changed}.")
    print(f"Polished {changed} HTML pages; fixed literal newline artifacts and unified the shared interface.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
