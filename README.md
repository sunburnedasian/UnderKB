# UnderKB

A static, browser-based image compressor. Images are processed locally in the visitor's browser; they are not uploaded to an UnderKB application server.

## Features
- Compress to a chosen maximum size (20 / 50 / 100 / 200 KB presets, or custom).
- JPG, PNG and WebP input; WebP or JPG output.
- Quality adjustment first, with optional resizing when necessary.
- Multi-file selection and drag-and-drop.
- Responsive interface and privacy notice.

## Run locally
Serve this directory with any static file server, for example:
```bash
python3 -m http.server 8000
```

## Publish with GitHub Pages
This is a static site; it has no build step, backend, database, or environment variables.
1. Open Settings → Pages.
2. Set Source to Deploy from a branch.
3. Select branch `main` and folder `/(root)`, then save.
4. GitHub Pages will publish the site at https://sunburnedasian.github.io/UnderKB/.

## Privacy
Image compression happens in the browser with the Canvas API. Your images are not uploaded to an UnderKB server.

Deployment check: GitHub Pages source is configured to GitHub Actions.
