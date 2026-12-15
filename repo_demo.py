import html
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
    (out / "index.html").write_text(build_page(cfg, readme), encoding="utf-8")
    print("готово:", out / "index.html")


if __name__ == "__main__":
    main()
