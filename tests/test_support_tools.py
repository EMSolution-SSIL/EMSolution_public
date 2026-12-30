import copy
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import catalog
import install_skills
import pmsm_preflight
import validate_kit

def fixture():
    def entry(version, path, title, aliases=(), device=()):
        return {"id": version + ":ja:" + path, "docs_version": version, "language": "ja",
                "doc_id": path, "title": title, "aliases": list(aliases),
                "devices": list(device), "category": "materials"}
    return {"latest": "2026.09", "entries": [
        entry("2026.09", "magnet", "永久磁石", ["MAGNET", "磁石"], ["pmsm"]),
        entry("next", "induction", "誘導機", ["slip"], ["induction-motor"]),
        entry("next", "magnet", "Permanent magnet", ["MAGNET"], ["pmsm"])
    ]}

class CatalogTests(unittest.TestCase):
    def test_latest_does_not_fall_back_to_next(self):
        self.assertEqual(catalog.search(fixture(), "誘導機"), [])
    def test_explicit_next(self):
        self.assertEqual(catalog.search(fixture(), "誘導機", version="next")[0]["doc_id"], "induction")
    def test_unknown_version(self):
        with self.assertRaises(ValueError):
            catalog.search(fixture(), "MAGNET", version="old")
    def test_alias_casefold_and_width(self):
        self.assertEqual(catalog.search(fixture(), "ＭＡＧＮＥＴ")[0]["doc_id"], "magnet")
    def test_category_and_device(self):
        self.assertEqual(catalog.search(fixture(), "", device="pmsm")[0]["doc_id"], "magnet")
        self.assertEqual(catalog.search(fixture(), "", device="transformer"), [])
        self.assertEqual(catalog.search(fixture(), "", category="results"), [])
    def test_positive_limit(self):
        with self.assertRaises(ValueError):
            catalog.search(fixture(), "", limit=0)
    def test_sphinx_is_data(self):
        self.assertEqual(catalog.parse_sphinx('Search.setIndex({"docnames":["a"],"titles":["A"]});')["docnames"], ["a"])
        with self.assertRaises((ValueError, json.JSONDecodeError)):
            catalog.parse_sphinx('Search.setIndex(__import__("os"))')
    def test_sphinx_count_mismatch(self):
        with self.assertRaises(ValueError):
            catalog.parse_sphinx('Search.setIndex({"docnames":["a"],"titles":[]})')
    def test_document_path_traversal(self):
        for value in ["../private", "/absolute", "x/../../private", r"x\private", "https://example.com"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                catalog.page_path(value)
    def test_snapshot_has_both_versions_and_languages(self):
        data = catalog.load_catalog()
        pairs = {(e["docs_version"], e["language"]) for e in data["entries"]}
        self.assertEqual(pairs, {("2026.09", "ja"), ("2026.09", "en"), ("next", "ja"), ("next", "en")})
        self.assertTrue(catalog.search(data, "POTNODE"))
    def test_catalog_cli_does_not_require_mcp_or_site_packages(self):
        result = subprocess.run([sys.executable, "-S", str(ROOT / "scripts/catalog.py"), "search", "POTNODE", "--limit", "1"],
                                capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout))
    def test_unknown_language(self):
        with self.assertRaises(ValueError):
            catalog.search(fixture(), "", language="xx")
    def test_cli_json_uses_utf8(self):
        result = subprocess.run([sys.executable, str(ROOT / "scripts/catalog.py"), "search", "POTNODE", "--limit", "1"],
                                capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("節点", json.loads(result.stdout)[0]["title"])

class InstallerTests(unittest.TestCase):
    def test_copy_and_do_not_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "skills"
            install_skills.install(["emsolution-docs"], destination)
            original = (destination / "emsolution-docs/SKILL.md").read_bytes()
            with self.assertRaises(FileExistsError):
                install_skills.install(["emsolution-docs"], destination)
            self.assertEqual((destination / "emsolution-docs/SKILL.md").read_bytes(), original)
    def test_dry_run_does_not_create_destination(self):
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "absent"
            install_skills.install(["emsolution-docs"], destination, dry_run=True)
            self.assertFalse(destination.exists())
    def test_validate_all_before_copy(self):
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "absent"
            with self.assertRaises(ValueError):
                install_skills.install(["emsolution-docs", "missing"], destination)
            self.assertFalse(destination.exists())
    def test_reject_names_and_duplicates(self):
        with tempfile.TemporaryDirectory() as temp:
            for names in [["../x"], ["/absolute"], ["emsolution-docs", "emsolution-docs"], []]:
                with self.subTest(names=names), self.assertRaises(ValueError):
                    install_skills.install(names, temp)
    def test_single_skill_references_are_self_contained(self):
        with tempfile.TemporaryDirectory() as temp:
            names = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
            install_skills.install(names, temp)
            self.assertEqual(validate_kit.relative_link_errors(Path(temp)), [])
            for name in names:
                self.assertTrue((Path(temp) / name / "references/licensing/LICENSE.md").exists())

class PmsmTests(unittest.TestCase):
    def setUp(self):
        self.request = json.loads((ROOT / "case-studies/pmsm-dmodel/study-request.json").read_text(encoding="utf-8"))
    def test_frequency_time_and_rms(self):
        result = pmsm_preflight.preflight(self.request)
        self.assertEqual(result["electrical_frequency_hz"], 50)
        self.assertEqual(result["mechanical_degrees_per_electrical_cycle"], 180)
        self.assertAlmostEqual(result["electrical_period_s"], 0.02)
        self.assertAlmostEqual(result["requested_time_step_s"], 1 / 6000)
        self.assertAlmostEqual(result["sinusoidal_phase_current_peak_a"][1], 3 * math.sqrt(2))
        self.assertFalse(result["solver_executed"])
        self.assertTrue(result["unresolved"])
    def test_does_not_change_request(self):
        saved = copy.deepcopy(self.request)
        pmsm_preflight.preflight(self.request)
        self.assertEqual(self.request, saved)
    def test_invalid_numeric_inputs(self):
        paths = [("machine", "poles", 3), ("machine", "slots", 1.5),
                 ("conditions", "rotor_speed_rpm", 0), ("conditions", "rotor_speed_rpm", float("nan")),
                 ("conditions", "samples_per_electrical_cycle", True),
                 ("conditions", "samples_per_electrical_cycle", 12.5)]
        for section, key, value in paths:
            request = copy.deepcopy(self.request); request[section][key] = value
            with self.subTest(section=section, key=key, value=value), self.assertRaises(ValueError):
                pmsm_preflight.preflight(request)
    def test_invalid_currents(self):
        for values in [[], [-1], [True], [float("inf")]]:
            request = copy.deepcopy(self.request); request["conditions"]["phase_current_rms_a"] = values
            with self.subTest(values=values), self.assertRaises(ValueError):
                pmsm_preflight.preflight(request)
    def test_solver_input_not_accepted_as_study_request(self):
        with self.assertRaises(ValueError):
            pmsm_preflight.preflight({"2_Analysis_Type": {}})
    def test_non_sinusoidal_current_is_not_converted(self):
        self.request["conditions"]["waveform"] = "square"
        with self.assertRaises(ValueError):
            pmsm_preflight.preflight(self.request)
    def test_different_machine_is_not_presented_as_dmodel(self):
        self.request["machine"]["poles"] = 6
        with self.assertRaises(ValueError):
            pmsm_preflight.preflight(self.request)
    def test_nonfinite_derived_output_is_rejected(self):
        self.request["conditions"]["phase_current_rms_a"] = [1.7e308]
        with self.assertRaises(ValueError):
            pmsm_preflight.preflight(self.request)
    def test_cli_retains_unverified_status(self):
        result = subprocess.run([sys.executable, str(ROOT / "scripts/pmsm_preflight.py")],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertFalse(json.loads(result.stdout)["solver_executed"])

class DistributionTests(unittest.TestCase):
    def test_offline_kit_validation(self):
        report = validate_kit.validate()
        self.assertTrue(report["ok"], report)
        self.assertEqual(set(report["skills"]), {
            "emsolution-docs", "emsolution-input-check", "emsolution-analysis",
            "emsolution-results", "emsolution-case-pmsm-dmodel",
            "emsolution-transformer-reactor", "emsolution-solenoid-actuator"
        })
    def test_local_virtual_environment_is_not_a_distributed_asset(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); (root / ".venv").mkdir(); (root / "docs").mkdir()
            (root / ".venv/invalid.json").write_text("not json", encoding="utf-8")
            (root / ".venv/native.pyd").write_bytes(b"local dependency")
            (root / "docs/keep.md").write_text("public", encoding="utf-8")
            self.assertEqual([p.relative_to(root).as_posix() for p in validate_kit.public_files(root)], ["docs/keep.md"])
    def test_strict_json_rejects_duplicates_and_nonfinite(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "invalid.json"
            for content in ['{"a":1,"a":2}', '{"a":NaN}']:
                path.write_text(content, encoding="utf-8")
                with self.assertRaises(ValueError):
                    validate_kit.strict_json(path)
    def test_public_files_have_no_private_origin_or_binary(self):
        forbidden = ("ems_development_management", "github.com/kaimorih/src", "C:\\EMSolution\\build\\EMSolBuild_VS2022")
        for directory in ["skills", "docs", "guides", "case-studies", "templates"]:
            for path in (ROOT / directory).rglob("*"):
                if path.is_file():
                    text = path.read_text(encoding="utf-8")
                    self.assertFalse(any(value in text for value in forbidden), str(path))
        self.assertFalse(any(path.suffix.lower() in {".dxf", ".pyd"} for path in validate_kit.public_files(ROOT)))

if __name__ == "__main__":
    unittest.main()
