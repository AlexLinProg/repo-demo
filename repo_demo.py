import html
import shutil
import tomllib
from pathlib import Path

import md


def load_config(path):
    with open(path, "rb") as f:
        return tomllib.load(f)


def commands_block(cmds):
    if not cmds:
        return ""
    code = html.escape("\n".join(cmds))
    return f"""<section>
<h2>Как запустить</h2>
<pre><code>{code}</code></pre>
</section>"""


def screenshots_block(shots):
    if not shots:
        return ""
    items = []
    for shot in shots:
        src = html.escape(shot["file"])
        alt = html.escape(shot.get("alt", ""))
        cap = f"<figcaption>{alt}</figcaption>" if alt else ""
        items.append(f'<figure><a href="{src}"><img src="{src}" alt="{alt}" loading="lazy"></a>{cap}</figure>')
    return '<section>\n<h2>Скриншоты</h2>\n<div class="shots">\n' + "\n".join(items) + "\n</div>\n</section>"


def copy_screenshots(shots, root, out):
    for shot in shots:
        dst = out / shot["file"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / shot["file"], dst)


def build_page(cfg, readme=""):
    title = html.escape(cfg.get("title", "project"))
    desc = html.escape(cfg.get("description", ""))
    return f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>{title}</title>
</head>
<body>
<h1>{title}</h1>
<p>{desc}</p>
{commands_block(cfg.get("commands", []))}
{screenshots_block(cfg.get("screenshots", []))}
<article>
{md.render(readme)}
</article>
</body>
</html>
"""


def main():
    cfg = load_config("demo.toml")
    readme = Path("README.md").read_text(encoding="utf-8")
    out = Path("site")
    out.mkdir(exist_ok=True)
    copy_screenshots(cfg.get("screenshots", []), Path("."), out)
    (out / "index.html").write_text(build_page(cfg, readme), encoding="utf-8")
    print("готово:", out / "index.html")


if __name__ == "__main__":
    main()
