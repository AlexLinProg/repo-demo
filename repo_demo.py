import html
import tomllib
from pathlib import Path


def load_config(path):
    with open(path, "rb") as f:
        return tomllib.load(f)


def build_page(cfg):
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
</body>
</html>
"""


def main():
    cfg = load_config("demo.toml")
    out = Path("site")
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(build_page(cfg), encoding="utf-8")
    print("готово:", out / "index.html")


if __name__ == "__main__":
    main()
