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
sys.path.insert(0, str(ROOT / "mcp_servers/emsolution"))
from emsolution_mcp.catalog import normalized, parse_sphinx, page_path, select_version, search
BASE = "https://emsolution-ssil.github.io/EMSolutionDocs/"
CATALOG = ROOT / "docs/catalog.json"



def public_bytes(relative):
    url = urllib.parse.urljoin(BASE, relative)
    if not url.startswith(BASE):
        raise ValueError("Only the published EMSolutionDocs site is supported")
    request = urllib.request.Request(url, headers={"User-Agent": "EMSolution-public-catalog/0.1"})
    with urllib.request.urlopen(request, timeout=35) as response:
        if not response.url.startswith(BASE):
            raise ValueError("Unexpected redirect outside published Docs")
        return response.read()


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
    "emsolution-solenoid-actuator": ["handbook/inputControl/2_Analysis_Type",
        "handbook/inputControl/16_Material_Properties", "handbook/inputControl/16_1_3D_Element_Properties",
        "handbook/inputControl/20_BH_Curve", "handbook/inputControl/17_1_COIL",
        "handbook/inputControl/17_4_PHICOIL", "handbook/inputControl/17_8_CIRCUIT",
        "handbook/inputControl/18_Time_Function", "handbook/inputControl/13_Boundary_Conditions",
        "handbook/inputControl/11_Print_Output", "handbook/inputControl/10_3_Post_Files",
        "handbook/inputControl/calculation_formula", "handbook/output_files/4_output.json"],
    "emsolution-transformer-reactor": ["handbook/inputControl/2_Analysis_Type",
        "handbook/inputControl/16_1_3D_Element_Properties", "handbook/inputControl/16_2_2D_Element_Properties",
        "handbook/inputControl/20_BH_Curve", "handbook/inputControl/17_1_COIL",
        "handbook/inputControl/17_4_PHICOIL", "handbook/inputControl/17_8_CIRCUIT",
        "handbook/inputControl/18_Time_Function", "handbook/inputControl/13_Boundary_Conditions",
        "handbook/inputControl/4_Shape_Function_Order_Added_Features",
        "handbook/inputControl/10_3_Post_Files", "handbook/inputControl/11_Print_Output"],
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
    output += ["## このキットの機器・ケース", "", "- [PMSMの設定ガイド](../guides/devices/pmsm.md)", "- [Dモデルのケーススタディ](../case-studies/pmsm-dmodel/README.md)", "- [変圧器・リアクトルの設定ガイド](../guides/devices/transformer-reactor.md)", "- [ギャップ付き鉄心リアクトル](../case-studies/gapped-core-reactor/README.md)", "- [ソレノイド・アクチュエータの設定ガイド](../guides/devices/solenoid-actuator.md)", "- [静止位置の電磁力ケース](../case-studies/solenoid-static-force/README.md)", ""]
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
        shutil.copyfile(root / "docs/using-docs-mcp.md", target.parent / "docs-mcp.md")
        for filename in ["LICENSE.md", "LICENSE-DOCUMENTATION.md", "LICENSE-SAMPLE-CODE.md", "NOTICE.md", "TRADEMARKS.md"]:
            license_target = root / "skills" / name / "references/licensing" / filename
            license_target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / filename, license_target)
    guide = (root / "guides/devices/pmsm.md").read_text(encoding="utf-8")
    guide = guide.replace("公開Docsの入力設定、目的別ガイド、Dモデルの具体的な出典は各skillのreferences/docs-links.mdとcase-studies/pmsm-dmodelを参照してください。", "公開Docsはdocs-links.md、Dモデルの出典と手順はcase-brief.mdを参照してください。")
    (root / "skills/emsolution-case-pmsm-dmodel/references/pmsm-guide.md").write_text(guide, encoding="utf-8")
    brief = (root / "case-studies/pmsm-dmodel/README.md").read_text(encoding="utf-8")
    brief = brief.replace("../../guides/devices/pmsm.md", "pmsm-guide.md")
    brief = brief.replace("expected/README.mdには評価する量を記載しています。参照元の数値を汎用の合格基準にしていません。", "比較する量・条件はpmsm-guide.mdを参照。参照元の数値を汎用の合格基準にしていません。")
    brief = brief.replace("study-request.jsonはこの支援キットの計画用JSON", "../assets/study-request.jsonはこの支援キットの計画用JSON")
    brief = brief.replace("manifest.jsonは出典と確認段階を記録します。", "公開キット全体のcase manifestは出典と確認段階を記録します。")
    (root / "skills/emsolution-case-pmsm-dmodel/references/case-brief.md").write_text(brief, encoding="utf-8")
    shutil.copyfile(root / "case-studies/pmsm-dmodel/study-request.json", root / "skills/emsolution-case-pmsm-dmodel/assets/study-request.json")
    reactor_skill = root / "skills/emsolution-transformer-reactor"
    reactor_guide = (root / "guides/devices/transformer-reactor.md").read_text(encoding="utf-8")
    reactor_guide = reactor_guide.replace("../../case-studies/gapped-core-reactor/README.md", "case-brief.md")
    (reactor_skill / "references/transformer-reactor-guide.md").write_text(reactor_guide, encoding="utf-8")
    reactor_brief = (root / "case-studies/gapped-core-reactor/README.md").read_text(encoding="utf-8")
    reactor_brief = reactor_brief.replace("../../guides/devices/transformer-reactor.md", "transformer-reactor-guide.md")
    for filename in ["study-request.json", "manifest.json"]:
        reactor_brief = reactor_brief.replace("](" + filename + ")", "](../assets/" + filename + ")")
    (reactor_skill / "references/case-brief.md").write_text(reactor_brief, encoding="utf-8")
    (reactor_skill / "assets").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(root / "case-studies/gapped-core-reactor/study-request.json", reactor_skill / "assets/study-request.json")
    reactor_manifest = json.loads((root / "case-studies/gapped-core-reactor/manifest.json").read_text(encoding="utf-8"))
    reactor_manifest["docs"]["evidence"] = "docs-evidence.json"
    shutil.copyfile(root / "docs/transformer-reactor-mcp-evidence.json", reactor_skill / "assets/docs-evidence.json")
    (reactor_skill / "assets/manifest.json").write_text(json.dumps(reactor_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    solenoid_skill = root / "skills/emsolution-solenoid-actuator"
    solenoid_guide = (root / "guides/devices/solenoid-actuator.md").read_text(encoding="utf-8")
    solenoid_guide = solenoid_guide.replace("../../case-studies/solenoid-static-force/README.md", "case-brief.md")
    (solenoid_skill / "references/solenoid-actuator-guide.md").write_text(solenoid_guide, encoding="utf-8")
    solenoid_brief = (root / "case-studies/solenoid-static-force/README.md").read_text(encoding="utf-8")
    solenoid_brief = solenoid_brief.replace("../../guides/devices/solenoid-actuator.md", "solenoid-actuator-guide.md")
    for filename in ["study-request.json", "manifest.json"]:
        solenoid_brief = solenoid_brief.replace("](" + filename + ")", "](../assets/" + filename + ")")
    (solenoid_skill / "references/case-brief.md").write_text(solenoid_brief, encoding="utf-8")
    (solenoid_skill / "assets").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(root / "case-studies/solenoid-static-force/study-request.json", solenoid_skill / "assets/study-request.json")
    solenoid_manifest = json.loads((root / "case-studies/solenoid-static-force/manifest.json").read_text(encoding="utf-8"))
    solenoid_manifest["docs"]["evidence"] = "docs-evidence.json"
    shutil.copyfile(root / "docs/solenoid-actuator-mcp-evidence.json", solenoid_skill / "assets/docs-evidence.json")
    (solenoid_skill / "assets/manifest.json").write_text(json.dumps(solenoid_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    package = root / "mcp_servers/emsolution"
    if package.exists():
        target = package / "emsolution_mcp/data/catalog.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / "docs/catalog.json", target)
        for filename in ["LICENSE.md", "LICENSE-DOCUMENTATION.md", "LICENSE-SAMPLE-CODE.md", "NOTICE.md", "TRADEMARKS.md"]:
            target = package / "licenses" / filename
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / filename, target)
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
