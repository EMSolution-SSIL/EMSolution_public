"""Extract the public Sphinx article while preserving literal code text."""
from dataclasses import dataclass, field
from html.parser import HTMLParser
import re
import urllib.parse

SKIP = {"script", "style", "nav", "aside", "footer", "header", "svg", "button", "iframe", "noscript"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

@dataclass
class Node:
    tag: str
    attrs: dict = field(default_factory=dict)
    children: list = field(default_factory=list)
    parent: object = None

    def walk(self):
        yield self
        for child in self.children:
            if isinstance(child, Node):
                yield from child.walk()

    def text(self):
        if self.tag in SKIP or "headerlink" in self.attrs.get("class", "").split():
            return ""
        return "".join(child.text() if isinstance(child, Node) else child for child in self.children)

class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("document")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, dict(attrs), parent=self.stack[-1])
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, value):
        self.stack[-1].children.append(value)

def article(root):
    nodes = list(root.walk())
    for tag, predicate in [
        ("article", lambda n: "bd-article" in n.attrs.get("class", "")),
        ("div", lambda n: n.attrs.get("role") == "main"),
        ("main", lambda n: True),
        ("article", lambda n: True)]:
        found = next((n for n in nodes if n.tag == tag and predicate(n)), None)
        if found:
            return found
    raise ValueError("No public article/main content found in HTML")

def inline(value):
    return re.sub(r"\s+", " ", value).strip()

def render(node, base_url, language=""):
    if isinstance(node, str):
        return re.sub(r"\s+", " ", node)
    if node.tag in SKIP or set(node.attrs.get("class", "").split()) & {"headerlink", "linenos"}:
        return ""
    for item in node.attrs.get("class", "").split():
        if item.startswith(("highlight-", "language-")):
            language = item.split("-", 1)[1]
    children = lambda: "".join(render(child, base_url, language) for child in node.children)
    if node.tag == "pre":
        code = node.text()
        longest = max((len(s) for s in re.findall(chr(96) + r"+", code)), default=0)
        fence = chr(96) * max(3, longest + 1)
        return "\n\n" + fence + language + "\n" + code.rstrip("\n") + "\n" + fence + "\n\n"
    if node.tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
        return "\n\n" + "#" * int(node.tag[1]) + " " + inline(node.text()) + "\n\n"
    if node.tag == "a":
        value = children().strip()
        target = node.attrs.get("href", "")
        return f"[{value}]({urllib.parse.urljoin(base_url, target)})" if value and target else value
    if node.tag == "code":
        value = node.text()
        fence = chr(96) * (2 if chr(96) in value else 1)
        return fence + value + fence
    if node.tag == "ol":
        start = node.attrs.get("start", "1")
        start = int(start) if start.isdigit() else 1
        values = [c for c in node.children if isinstance(c, Node) and c.tag == "li"]
        return "\n\n" + "\n".join(str(start + i) + ". " + "".join(render(c, base_url, language) for c in item.children).strip() for i, item in enumerate(values)) + "\n\n"
    if node.tag == "table" and not any(n.tag == "pre" for n in node.walk()):
        rows = []
        for row in (n for n in node.walk() if n.tag == "tr"):
            cells = [inline(c.text()).replace("|", "\\|") for c in row.children if isinstance(c, Node) and c.tag in {"td", "th"}]
            if cells:
                rows.append("| " + " | ".join(cells) + " |")
                if len(rows) == 1 and any(isinstance(c, Node) and c.tag == "th" for c in row.children):
                    rows.append("| " + " | ".join("---" for _ in cells) + " |")
        return "\n\n" + "\n".join(rows) + "\n\n"
    if node.tag == "li":
        return "\n- " + children().strip() + "\n"
    if node.tag == "tr":
        if any(n.tag == "pre" for n in node.walk()):
            return children()
        cells = [inline(c.text()).replace("|", "\\|") for c in node.children
                 if isinstance(c, Node) and c.tag in {"td", "th"}]
        return "\n| " + " | ".join(cells) + " |\n" if cells else children()
    if node.tag == "br":
        return "\n"
    if node.tag == "img":
        return "[Image: " + node.attrs.get("alt", "") + "]"
    if node.tag in {"p", "div", "section", "table", "blockquote", "dl", "dt", "dd", "ul", "ol"}:
        return "\n\n" + children().strip() + "\n\n"
    return children()

def extract(source, url, section=None):
    parser = Tree()
    parser.feed(source)
    main = article(parser.root)
    sections = []
    for node in main.walk():
        if node.tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            identity = node.attrs.get("id") or (node.parent.attrs.get("id") if node.parent else None)
            sections.append({"id": identity, "title": inline(node.text()), "level": int(node.tag[1])})
    selected = main
    if section:
        section = urllib.parse.unquote(section.lstrip("#"))
        selected = next((n for n in main.walk() if n.attrs.get("id") == section), None)
        if selected is None:
            raise ValueError("Section not found; use an id from the returned sections list")
        while selected.parent is not None and selected.tag != "section" and selected.parent is not main:
            selected = selected.parent
    content = render(selected, url).strip() + "\n"
    if not content.strip():
        return "", sections
    return content, sections
