import html
import re

# маленький рендер markdown, только то что обычно бывает в README

LIST_ITEM = re.compile(r"\s{0,3}([-*+]|\d+\.)\s+(.*)")


def safe_url(url):
    # javascript: и прочее в ссылках не пускаем
    if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", url) and not url.startswith(("http:", "https:", "mailto:")):
        return "#"
    return url


def inline(text):
    # сначала прячем `код`, чтобы внутри него ничего не размечалось
    codes = []

    def keep_code(m):
        codes.append(m.group(1))
        return f"\x00{len(codes) - 1}\x00"

    text = re.sub(r"`([^`]+)`", keep_code, text)
    text = html.escape(text, quote=False)
    text = re.sub(
        r"!\[([^\]]*)\]\(([^)\s]+)\)",
        lambda m: f'<img src="{safe_url(m.group(2)).replace(chr(34), "&quot;")}" alt="{m.group(1).replace(chr(34), "&quot;")}" loading="lazy">',
        text,
    )
    text = re.sub(
        r"\[([^\]]+)\]\(([^)\s]+)\)",
        lambda m: f'<a href="{safe_url(m.group(2)).replace('"', "&quot;")}">{m.group(1)}</a>',
        text,
    )
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: "<code>" + html.escape(codes[int(m.group(1))]) + "</code>", text)


def render(text):
    out = []
    para = []
    lines = text.splitlines()
    i = 0

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            flush()
            lang = line[3:].strip()
            code = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            cls = f' class="lang-{html.escape(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>" + html.escape("\n".join(code)) + "</code></pre>")
            i += 1
            continue
        item = LIST_ITEM.match(line)
        if item:
            flush()
            ordered = item.group(1)[0].isdigit()
            items = []
            while i < len(lines):
                item = LIST_ITEM.match(lines[i])
                if item:
                    items.append(item.group(2))
                elif lines[i].startswith("  ") and items:
                    items[-1] += " " + lines[i].strip()
                else:
                    break
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(t)}</li>" for t in items) + f"</{tag}>")
            continue
        m = re.match(r"(#{1,6})\s+(.*)", line)
        if m:
            flush()
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2).strip())}</h{n}>")
        elif not line.strip():
            flush()
        else:
            para.append(line.strip())
        i += 1
    flush()
    return "\n".join(out)
