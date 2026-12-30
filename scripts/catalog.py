"""Public-docs metadata catalog. Standard library only; no native solver import."""
from __future__ import annotations
import argparse
import sys
from collections import Counter
from datetime import datetime, timezone
import hashlib
import html
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import unicodedata
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://emsolution-ssil.github.io/EMSolutionDocs/"
CATALOG = ROOT / "docs/catalog.json"

def normalized(value):
    return unicodedata.normalize("NFKC", str(value)).casefold()

def parse_sphinx(text):
    text = text.strip()
    prefix = "Search.setIndex("
    if not text.startswith(prefix):
        raise ValueError("Not a Sphinx search index")
    body = text[len(prefix):].rstrip(";").rstrip()
    if not body.endswith(")"):
        raise ValueError("Incomplete Sphinx search index")
    result = json.loads(body[:-1])
    if not isinstance(result, dict) or len(result["docnames"]) != len(result["titles"]):
        raise ValueError("Invalid search index document list")
    return result

def public_bytes(relative):
    url = urllib.parse.urljoin(BASE, relative)
    if not url.startswith(BASE):
        raise ValueError("Only the published EMSolutionDocs site is supported")
    request = urllib.request.Request(url, headers={"User-Agent": "EMSolution-public-catalog/0.1"})
    with urllib.request.urlopen(request, timeout=35) as response:
        if not response.url.startswith(BASE):
            raise ValueError("Unexpected redirect outside published Docs")
        return response.read()

def page_path(value):
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or "\\" in value or "://" in value:
        raise ValueError("Unsafe public document path")
    return path.as_posix()

def classify(path, title, topics):
    category, devices, aliases = "overview", set(), set()
    for rule in topics:
        if any(normalized(token) in normalized(path) for token in rule["path_contains"]):
            category = rule.get("category", category)
            devices.update(rule.get("devices", []))
            aliases.update(rule.get("aliases", []))
    return category, sorted(devices), sorted(aliases)

def refresh(root=ROOT):
    versions_raw = public_bytes("versions.json")
    versions = json.loads(versions_raw)
    topics = json.loads((root / "docs/topics.json").read_text(encoding="utf-8"))["rules"]
    entries, snapshots, seen = [], [], set()
    for release in versions["releases"]:
        version = release["version"]
        for language in release["languages"]:
            prefix = release["roots"][language].strip("/")
            raw = public_bytes(prefix + "/searchindex.js")
            index = parse_sphinx(raw.decode("utf-8"))
            snapshots.append({"version": version, "language": language,
                              "public_url": BASE + prefix + "/searchindex.js",
                              "sha256": hashlib.sha256(raw).hexdigest(),
                              "document_count": len(index["docnames"])})
            for path, raw_title in zip(index["docnames"], index["titles"]):
                path = page_path(path)
                identity = f"{version}:{language}:{path}"
                if identity in seen:
                    raise ValueError("Duplicate document: " + identity)
                seen.add(identity)
                title = html.unescape(re.sub("<[^>]*>", "", raw_title))
                category, devices, aliases = classify(path, title, topics)
                entries.append({"id": identity, "doc_id": path, "docs_version": version,
                                "language": language, "title": title, "category": category,
                                "devices": devices, "aliases": aliases,
                                "public_url": BASE + prefix + "/" + urllib.parse.quote(path, safe="/") + ".html",
                                "provenance": "published-sphinx-index",
                                "applicability": "Document availability only; product acceptance/analysis unverified"})
    result = {"schema_version": 1, "generated_at": datetime.now(timezone.utc).isoformat(),
              "latest": versions["latest"], "versions_url": BASE + "versions.json",
              "versions_sha256": hashlib.sha256(versions_raw).hexdigest(),
              "snapshots": snapshots, "entries": sorted(entries, key=lambda e: e["id"])}
    (root / "docs/catalog.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result

def load_catalog(path=CATALOG):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def select_version(catalog, version):
    version = catalog["latest"] if version == "latest" else version
    if version not in {e["docs_version"] for e in catalog["entries"]}:
        raise ValueError("Unknown Docs version: " + version)
    return version

def search(catalog, query="", *, version="latest", language="ja", category=None, device=None, limit=10):
    version = select_version(catalog, version)
    if language not in {"ja", "en"} or limit < 1:
        raise ValueError("Use language ja/en and positive limit")
    tokens = normalized(query).split()
    ranked = []
    for entry in catalog["entries"]:
        if entry["docs_version"] != version or entry["language"] != language:
            continue
        if category and entry["category"] != category:
            continue
        if device and device not in entry["devices"]:
            continue
        title = normalized(entry["title"])
        haystack = normalized(" ".join([entry["title"], entry["doc_id"], entry["category"],
                                       *entry["aliases"], *entry["devices"]]))
        if not all(token in haystack for token in tokens):
            continue
        score = sum(5 if token in title else 1 for token in tokens)
        ranked.append((-score, entry["doc_id"], entry))
    return [item[2] for item in sorted(ranked, key=lambda item: (item[0], item[1]))[:limit]]

PANELS = {
    "emsolution-docs": ["index", "handbook/inputControl/input", "api/reference",
        "sample_json/sample_json", "handbook/usage/index"],
    "emsolution-input-check": ["handbook/inputControl/input", "handbook/inputControl/0_Release_Number",
        "handbook/inputControl/16_Material_Properties", "handbook/inputControl/18_Time_Function",
        "handbook/inputControl/17_11_POTNODE", "sample_json/field_source_examples",
        "sample_json/bh_curve_examples", "handbook/usage/execution/json_input"],
    "emsolution-analysis": ["handbook/inputControl/2_Analysis_Type", "handbook/inputControl/10_1_Input_Files",
        "handbook/inputControl/5_Convergence_Conditions", "handbook/run/runPython", "api/reference",
        "handbook/usage/execution/analysis_modes", "handbook/usage/sources_circuits/region_factor"],
    "emsolution-results": ["handbook/output_files/4_output.json", "handbook/inputControl/9_Output_Step",
        "handbook/inputControl/11_Print_Output", "handbook/usage/postprocessing/flux_current",
        "handbook/usage/postprocessing/force", "handbook/usage/postprocessing/frequency"],
    "emsolution-case-pmsm-dmodel": ["api/examples", "api/reference",
        "handbook/inputControl/14_Periodic_Boundary_Conditions", "handbook/inputControl/17_7_MAGNET",
        "handbook/inputControl/17_9_NETWORK", "handbook/inputControl/18_Time_Function",
        "handbook/inputControl/19_Motoin", "handbook/usage/sources_circuits/region_factor",
        "handbook/usage/postprocessing/frequency"]
}

def render(root=ROOT):
    catalog = load_catalog(root / "docs/catalog.json")
    output = ["# 公開Docs分類リンク集", "",
              "公開Sphinx索引から生成したページ名とリンクです。本文の複製ではありません。",
              "文書の公開版と製品での対応・解析成功は別です。Nextは明示選択してください。", ""]
    for version in sorted({e["docs_version"] for e in catalog["entries"]}):
        output += ["## " + version + "（日本語）", ""]
        categories = sorted({e["category"] for e in catalog["entries"] if e["docs_version"] == version})
        for category in categories:
            output += ["### " + category, ""]
            for entry in catalog["entries"]:
                if entry["docs_version"] == version and entry["language"] == "ja" and entry["category"] == category:
                    output.append(f'- [{entry["title"]}]({entry["public_url"]})')
            output.append("")
    output += ["## このキットの機器・ケース", "", "- [PMSMの設定ガイド](../guides/devices/pmsm.md)", "- [Dモデルのケーススタディ](../case-studies/pmsm-dmodel/README.md)", ""]
    (root / "docs/topic-map.md").write_text("\n".join(output).rstrip() + "\n", encoding="utf-8")
    for name, paths in PANELS.items():
        lines = ["# このskillで参照する公開Docs", "",
                 "docs/catalog.jsonから生成した索引の部分集合。MCPがなければ通常のWeb読取りで参照する。",
                 "Nextのページは参考資料として明示し、対象製品の対応を別途確認する。",
                 "英語版は同じ文書の公開enルートを使用する。本文を取得していない場合は未取得と報告する。", ""]
        for path in paths:
            candidates = [e for e in catalog["entries"] if e["doc_id"] == path and e["language"] == "ja"]
            for entry in candidates:
                lines.append(f'- **{entry["docs_version"]}** [{entry["title"]}]({entry["public_url"]})')
                english = [e for e in catalog["entries"] if e["doc_id"] == path and
                           e["language"] == "en" and e["docs_version"] == entry["docs_version"]]
                if english:
                    lines.append(f'  [English]({english[0]["public_url"]})')
        target = root / "skills" / name / "references/docs-links.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(lines) + "\n", encoding="utf-8")
        for filename in ["LICENSE.md", "LICENSE-DOCUMENTATION.md", "LICENSE-SAMPLE-CODE.md", "NOTICE.md", "TRADEMARKS.md"]:
            license_target = root / "skills" / name / "references/licensing" / filename
            license_target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / filename, license_target)
    guide = (root / "guides/devices/pmsm.md").read_text(encoding="utf-8")
    guide = guide.replace("公開Docsの入力設定、目的別ガイド、Dモデルの具体的な出典は各skillのreferences/docs-links.mdとcase-studies/pmsm-dmodelを参照してください。", "公開Docsはdocs-links.md、Dモデルの出典と手順はcase-brief.mdを参照してください。")
    (root / "skills/emsolution-case-pmsm-dmodel/references/pmsm-guide.md").write_text(guide, encoding="utf-8")
    brief = (root / "case-studies/pmsm-dmodel/README.md").read_text(encoding="utf-8")
    brief = brief.replace("expected/README.mdには評価する量を記載しています。参照元の数値を汎用の合格基準にしていません。", "比較する量・条件はpmsm-guide.mdを参照。参照元の数値を汎用の合格基準にしていません。")
    brief = brief.replace("study-request.jsonはこの支援キットの計画用JSON", "../assets/study-request.jsonはこの支援キットの計画用JSON")
    brief = brief.replace("manifest.jsonは出典と確認段階を記録します。", "公開キット全体のcase manifestは出典と確認段階を記録します。")
    (root / "skills/emsolution-case-pmsm-dmodel/references/case-brief.md").write_text(brief, encoding="utf-8")
    shutil.copyfile(root / "case-studies/pmsm-dmodel/study-request.json", root / "skills/emsolution-case-pmsm-dmodel/assets/study-request.json")
    return Counter((e["docs_version"], e["language"]) for e in catalog["entries"])

def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["refresh", "render", "search"])
    parser.add_argument("query", nargs="?", default="")
    parser.add_argument("--version", default="latest")
    parser.add_argument("--lang", choices=["ja", "en"], default="ja")
    parser.add_argument("--category")
    parser.add_argument("--device")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args(argv)
    try:
        if args.command == "refresh":
            result = refresh()
            print(json.dumps({"entries": len(result["entries"]), "latest": result["latest"]}))
        elif args.command == "render":
            result = render()
            print(json.dumps({f"{v}/{lang}": n for (v, lang), n in sorted(result.items())}))
        else:
            result = search(load_catalog(), args.query, version=args.version, language=args.lang,
                            category=args.category, device=args.device, limit=args.limit)
            print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, str(exc) + "\n")

if __name__ == "__main__":
    raise SystemExit(main())
