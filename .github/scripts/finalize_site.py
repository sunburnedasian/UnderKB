from pathlib import Path
import re, sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
base = "https://sunburnedasian.github.io/UnderKB/"
old = "https://sunburnedasian.github.io/ClickCabinet/"

copy = {
"base64-tool": ("Base64: uses and limitations", "Base64 represents data with a limited set of text characters. It is often used in JSON fields, configuration files, email formats and API payloads when a system expects text. Encoding is not encryption: anyone who has the encoded string can decode it, so do not use Base64 to protect passwords, private keys or confidential information. Enter ordinary text to encode, or paste a Base64 string to decode it. The decoded result is interpreted as UTF-8 text. Missing characters, extra spaces or a truncated value can make a string invalid. Base64 increases data size; it is not a compression format. This tool is intended for text snippets, not large binary files."),
"image-converter": ("Choosing an image format", "JPG is widely supported and is often suitable for photographs and general uploads. PNG is useful for screenshots, crisp graphics and images that need transparency. WebP is a modern web format that can create compact images while retaining good visual quality. Select a source image, choose an output format and review the preview before saving. Lowering quality can reduce file size for lossy formats, but may create visible artefacts around text and fine edges. JPG does not support transparency, so check the background when converting an image with transparent areas. Changing a format does not guarantee a smaller file. For a strict upload-size limit, convert first, then use the image compressor and check the final size."),
"image-resizer": ("Image dimensions and file size", "Image dimensions are measured in pixels. Enter the width and height required by the destination, such as a form, website or document. Keep the aspect-ratio lock enabled when you want to avoid stretching faces, logos or other objects. Disable it only when a different shape is intentional. Resizing changes pixel dimensions; it does not set an exact file size in kilobytes. A 1200 by 800 image can still be large or small depending on its format, detail and compression. When a form specifies both dimensions and a maximum size, resize first and then use the image compressor. Enlarging a small source image cannot restore detail that was not present in the original. The tool creates a new copy and leaves the source file unchanged."),
"image-rotator": ("Rotating and flipping images", "Use a 90-degree rotation to correct a photo that is sideways or upside down. A quarter-turn may swap the width and height of a landscape or portrait image. Horizontal flipping creates a mirror image from left to right; vertical flipping reverses it from top to bottom. Review the preview carefully when an image contains text, signs, logos or directional symbols, because flipping reverses those details too. Rotate and flip operations change image orientation; they do not remove blur or improve the original image quality. Download the result as a separate copy so the source remains unchanged."),
"json-formatter": ("Formatting and validating JSON", "JSON is a text format used by web APIs, applications and configuration files. Minified JSON may appear as one long line; formatting adds indentation and line breaks so objects, arrays, keys and values are easier to inspect. The formatter parses the input as JSON, so invalid syntax produces an error instead of being treated as valid data. Common causes include missing commas, unmatched brackets, unquoted property names and trailing commas. Once the structure is valid, minifying removes unnecessary whitespace to create a compact representation. Formatting does not verify that the data is correct for a particular application or API. Avoid pasting credentials, access tokens or confidential records into any web page."),
"merge-pdf": ("Combining PDF files in order", "Select two or more PDF documents and arrange them in the order they should appear in the merged file. This is useful for joining reports, scanned sections, application documents or handouts into one file. After downloading, open the merged PDF and check page order, orientation and readability. Merging joins pages; it does not proofread the document or guarantee a smaller file. The combined PDF may be larger than each source file. The PDF helper library is loaded in your browser when the tool is used, and the selected files are processed on your device rather than uploaded to a ClickCabinet processing server. Large, image-heavy PDFs can require substantial browser memory."),
"split-pdf": ("Selecting PDF pages and ranges", "Enter the page numbers or ranges you want to keep. Separate entries with commas; for example, 1-3,5,8-10 selects pages 1 through 3, page 5 and pages 8 through 10. Page numbering starts at 1, matching the numbering normally shown in a PDF viewer. Check that every requested page exists in the source document. Open the downloaded PDF to confirm that it contains the intended pages and that they appear in the expected order. To create several separate files, repeat the operation with a different range for each output. The PDF helper library is loaded in your browser when needed, and the document is processed on your device. Very large PDFs may require more memory than a phone or older computer has available."),
"word-counter": ("Using word and character counts", "Use the editor to check word count, character count with spaces and character count without spaces while you write. These measures are useful for school assignments, application responses, articles, social posts and forms with length limits. Different platforms can apply slightly different rules to hyphenated words, abbreviations and sentence boundaries, so treat the result as a practical estimate. When a submission has a strict limit, the destination's own counter is the final authority. Character counts with spaces include whitespace between words; counts without spaces exclude it. Checking the count as you edit can help identify repetition and shorten a draft without losing its meaning. Text is analysed in your browser."),
"qr-code-generator": ("Creating and testing a QR code", "A QR code stores information in a pattern that a phone camera or scanner can read. Enter a website address or a short text message, generate the code and download the image. For a website, include the full address, such as https://example.com, and check it for typing mistakes. Scan the downloaded image with a phone before putting it on a poster, label or printed document. Very long text creates a denser pattern that can be harder to scan when printed small, so keep the encoded content concise. This generator creates a static QR code: the information is stored directly in the pattern. It does not provide scan analytics or let you change the destination after printing.")
}
titles = {
"compress-image-to-20kb": "Compress an Image to 20 KB | ClickCabinet",
"compress-image-to-50kb": "Compress an Image to 50 KB | ClickCabinet",
"compress-image-to-100kb": "Compress an Image to 100 KB | ClickCabinet",
"compress-image-to-200kb": "Compress an Image to 200 KB | ClickCabinet",
"image-compressor": "Image Compressor to 20–200 KB | ClickCabinet",
"image-resizer": "Resize Images to Exact Pixels | ClickCabinet",
"qr-code-generator": "Free QR Code Generator Online | ClickCabinet"
}
for f in root.rglob("*"):
    if not f.is_file() or f.suffix.lower() not in {".html",".xml",".txt",".json",".webmanifest"}:
        continue
    try:
        s = f.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        continue
    s = s.replace(old, base)
    s = s.replace(old.rstrip("/"), base.rstrip("/"))
    if f.suffix.lower() == ".html" and f.name == "index.html":
        rel = f.relative_to(root)
        canonical = base if rel.parent == Path(".") else base + rel.parent.as_posix().rstrip("/") + "/"
        s = re.sub(r'(<link rel="canonical" href=")[^"]+(")', lambda m: m.group(1)+canonical+m.group(2), s, count=1, flags=re.I)
        s = re.sub(r'(<meta property="og:url" content=")[^"]+(")', lambda m: m.group(1)+canonical+m.group(2), s, count=1, flags=re.I)
    f.write_text(s, encoding="utf-8")

marker = "<!-- clickcabinet-editorial-copy-v1 -->"
for slug, (heading, paragraph) in copy.items():
    f = root / slug / "index.html"
    if not f.exists():
        raise SystemExit("Missing " + str(f))
    s = f.read_text(encoding="utf-8")
    if marker not in s:
        start = s.find('<section class="tool-notes">')
        end = s.find("</section>", start)
        if start < 0 or end < 0:
            raise SystemExit("tool-notes section missing in " + slug)
        article = "\\n" + marker + '\\n<article class="tool-note"><h3>' + heading + "</h3><p>" + paragraph + "</p></article>\\n"
        s = s[:end] + article + s[end:]
    if slug in titles:
        s = re.sub(r"<title>.*?</title>", "<title>"+titles[slug]+"</title>", s, count=1, flags=re.I|re.S)
    f.write_text(s, encoding="utf-8")

f = root / "compress-image-to-20kb" / "index.html"
if f.exists():
    s = f.read_text(encoding="utf-8")
    s = re.sub(r'(<meta name="description" content=")[^"]+(")',
      r'\1Compress an image to 20 KB or less for forms and uploads. Reduce JPG, PNG or WebP images in your browser.\2',
      s, count=1, flags=re.I)
    f.write_text(s, encoding="utf-8")

for f in root.rglob("*.html"):
    s = f.read_text(encoding="utf-8")
    if old in s:
        raise SystemExit("Old canonical base remains: " + str(f))
for slug, title in {
    "compress-image-to-20kb": "Compress an Image to 20 KB | ClickCabinet",
    "compress-image-to-50kb": "Compress an Image to 50 KB | ClickCabinet",
    "compress-image-to-100kb": "Compress an Image to 100 KB | ClickCabinet",
    "image-compressor": "Image Compressor to 20-200 KB | ClickCabinet"
}.items():
    page = root / slug / "index.html"
    if page.exists():
        html = page.read_text(encoding="utf-8")
        low = html.lower()
        start = low.find("<title>")
        end = low.find("</title>", start)
        if start >= 0 and end >= 0:
            html = html[:start] + "<title>" + title + "</title>" + html[end + 8:]
            page.write_text(html, encoding="utf-8")

print("Normalized canonical URLs and added page guidance to " + str(len(copy)) + " tools.")
