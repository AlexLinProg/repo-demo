import argparse
import html
import re
import shutil
import sys
import tomllib
from pathlib import Path

import md

STYLE = """
:root { color-scheme: light dark; --bg: #f6f7f9; --fg: #1d2129; --muted: #5b6270; --line: #dde1e7; --code: #eceff3; --accent: #6b4fd8; }
@media (prefers-color-scheme: dark) {
  :root { --bg: #15171c; --fg: #e6e8ec; --muted: #9aa1ad; --line: #2a2e36; --code: #1f2229; --accent: #a28bff; }
}
body { margin: 0; background: var(--bg); color: var(--fg); font: 16px/1.6 system-ui, sans-serif; }
main { max-width: 52rem; margin: 0 auto; padding: clamp(1rem, 5vw, 3.5rem); }
header h1 { font-size: clamp(2.2rem, 7vw, 3.6rem); line-height: 1.1; margin: 0; }
.lead { font-size: 1.2rem; color: var(--muted); margin-top: .5rem; }
section, article { border-top: 1px solid var(--line); margin-top: 2rem; padding-top: .5rem; }
a { color: var(--accent); }
pre { background: var(--code); padding: 1rem; border-radius: 8px; overflow-x: auto; }
code { font: .9em/1.5 ui-monospace, monospace; }
:not(pre) > code { background: var(--code); padding: .1em .3em; border-radius: 4px; }
.shots { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr)); gap: 1rem; }
.repo { display: inline-block; padding: .35rem .9rem; border: 1px solid var(--accent); border-radius: 6px; text-decoration: none; }
.cmd { position: relative; }
.copy { position: absolute; top: .5rem; right: .5rem; font: inherit; font-size: .8rem; padding: .2rem .6rem;
  border: 1px solid var(--line); border-radius: 6px; background: var(--bg); color: var(--fg); cursor: pointer; }
figure { margin: 0; }
figcaption { color: var(--muted); font-size: .9rem; }
img { max-width: 100%; height: auto; border-radius: 6px; display: block; }
"""


class BuildError(Exception):
    pass


def load_config(path):
    try:
        with open(path, "rb") as f:
            cfg = tomllib.load(f)
    except FileNotFoundError:
        raise BuildError(f"нет конфига {path}, положи demo.toml рядом с README")
    except tomllib.TOMLDecodeError as e:
        raise BuildError(f"{path}: кривой toml ({e})")
    for shot in cfg.get("screenshots", []):
        if "file" not in shot:
            raise BuildError(f"{path}: у скриншота нет file")
    return cfg


def commands_block(cmds):
    if not cmds:
        return ""
    code = html.escape("\n".join(cmds))
    return f"""<section>
<h2>Как запустить</h2>
<div class="cmd"><pre><code>{code}</code></pre><button type="button" class="copy">скопировать</button></div>
</section>
<script>
document.querySelectorAll(".copy").forEach(btn => btn.addEventListener("click", () => {{
  navigator.clipboard.writeText(btn.previousElementSibling.innerText).then(() => {{
    btn.textContent = "скопировано";
    setTimeout(() => btn.textContent = "скопировать", 1500);
  }});
}}));
</script>"""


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


def copy_file(rel, root, out):
    # копируем только то, что внутри папки проекта, ../ наружу не пускаем
    src = (root / rel).resolve()
    if not src.is_relative_to(root.resolve()):
        raise BuildError(f"путь выходит за папку проекта: {rel}")
    if not src.is_file():
        raise BuildError(f"файл не найден: {root / rel}")
    dst = out / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def copy_screenshots(shots, root, out):
    for shot in shots:
        copy_file(shot["file"], root, out)


def readme_images(readme):
    # картинки из README с относительными путями, ссылки на сайты не трогаем
    for path in re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", readme):
        if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", path) or path.startswith(("/", "#")):
            continue
        yield path


def repo_link(url):
    if not url.startswith(("https://", "http://")):
        return ""
    return f'<p><a class="repo" href="{html.escape(url)}">код на GitHub</a></p>'


def build_page(cfg, readme=""):
    title = html.escape(cfg.get("title", "project"))
    desc = html.escape(cfg.get("description", ""))
    return f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{desc}">
<title>{title}</title>
<style>{STYLE}</style>
</head>
<body>
<main>
<header>
<h1>{title}</h1>
<p class="lead">{desc}</p>
{repo_link(cfg.get("repo", ""))}
</header>
{commands_block(cfg.get("commands", []))}
{screenshots_block(cfg.get("screenshots", []))}
<article>
{md.render(readme)}
</article>
</main>
</body>
</html>
"""


def build(config_path, out):
    # все пути в конфиге считаем от папки, где он лежит
    root = config_path.parent
    cfg = load_config(config_path)
    readme_path = root / cfg.get("readme", "README.md")
    if not readme_path.is_file():
        raise BuildError(f"нет README: {readme_path}")
    readme = readme_path.read_text(encoding="utf-8")
    out.mkdir(parents=True, exist_ok=True)
    copy_screenshots(cfg.get("screenshots", []), root, out)
    for img in readme_images(readme):
        try:
            copy_file(img, root, out)
        except BuildError as e:
            print("пропустил картинку из README:", e)
    (out / "index.html").write_text(build_page(cfg, readme), encoding="utf-8")
    return out / "index.html"


def main():
    parser = argparse.ArgumentParser(description="Собирает страничку проекта из README и demo.toml")
    parser.add_argument("--config", default="demo.toml", help="путь к demo.toml")
    parser.add_argument("--out", default="site", help="куда положить готовую страницу")
    args = parser.parse_args()
    try:
        page = build(Path(args.config), Path(args.out))
    except BuildError as e:
        sys.exit(f"ошибка: {e}")
    print("готово:", page)


if __name__ == "__main__":
    main()
