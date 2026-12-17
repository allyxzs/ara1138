import json, os, re, sys, threading, unittest, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from http.server import HTTPServer
from vision_support.core import (ACTIONS, chart_svg, contrast_ratio, contrast_verdict,
                                 demo_profile, parse_hex, plan, recommended_font_pt,
                                 relative_luminance)
from vision_support.server import Handler
from vision_support.web import PAGE

ROOT = os.path.join(os.path.dirname(__file__), "..")

class TestContrast(unittest.TestCase):
    def test_known_ratios(self):
        self.assertEqual(contrast_ratio("#000000", "#FFFFFF"), 21.0)
        self.assertEqual(contrast_ratio("#FFFFFF", "#000000"), 21.0)
        self.assertEqual(contrast_ratio("#FFFF00", "#000000"), 19.56)
        self.assertEqual(contrast_ratio("#777777", "#FFFFFF"), 4.48)
        self.assertEqual(contrast_ratio("#123456", "#123456"), 1.0)
        self.assertEqual(contrast_ratio("#000", "#FFF"), 21.0)
    def test_luminance_and_parse(self):
        self.assertEqual(relative_luminance("#000000"), 0.0)
        self.assertAlmostEqual(relative_luminance("#FFFFFF"), 1.0, places=6)
        self.assertEqual(parse_hex("#fF0"), (255, 255, 0))
        for bad in ["red", "#12", "#GGGGGG", "", None, 123]:
            with self.assertRaises(ValueError):
                parse_hex(bad)
    def test_verdicts(self):
        self.assertEqual(contrast_verdict(21), "AAA")
        self.assertEqual(contrast_verdict(7), "AAA")
        self.assertEqual(contrast_verdict(4.5), "AA")
        self.assertEqual(contrast_verdict(3), "AA-large-only")
        self.assertEqual(contrast_verdict(2.9), "fail")

class TestPlan(unittest.TestCase):
    def test_demo_plan(self):
        r = plan(demo_profile())
        self.assertEqual(r["contrast_ratio"], 4.48)
        self.assertFalse(r["passes_aa"])
        self.assertEqual(r["recommended_font_pt"], 28)
        self.assertEqual(r["screen_zoom_percent"], 233)
        self.assertEqual(r["target_lux"], 750)
        self.assertEqual(r["plan"][0]["code"], "fix_contrast")
        codes = [i["code"] for i in r["plan"]]
        for code in ["medication_labels", "stairs_rails", "task_lamp", "cut_glare",
                     "low_vision_rehab", "appointment_prep"]:
            self.assertIn(code, codes)
        self.assertEqual([i["priority"] for i in r["plan"]],
                         list(range(1, len(r["plan"]) + 1)))
        self.assertIn("emergency", r["disclaimer"])
    def test_good_profile_needs_no_contrast_fix(self):
        r = plan({"needs": [], "tasks": ["screen"], "lighting": "good",
                  "currentFontPt": 18, "foreground": "#FFFF00", "background": "#000000"})
        self.assertTrue(r["passes_aaa"])
        self.assertNotIn("fix_contrast", [i["code"] for i in r["plan"]])
        self.assertGreaterEqual(r["recommended_font_pt"], 18)
    def test_font_recommendation(self):
        self.assertEqual(recommended_font_pt([], [], "good", 12), 16)
        self.assertEqual(recommended_font_pt(["low_vision"], ["reading"], "dim", 12), 24)
        self.assertLessEqual(recommended_font_pt(["low_vision", "contrast"],
                                                  ["reading", "medication"], "dim", 12), 32)
    def test_plan_languages(self):
        for lang, needle in [("en", "Practical support"), ("pt", "Suporte prático"),
                             ("es", "Apoyo práctico")]:
            r = plan(demo_profile(), lang)
            self.assertIn(needle, r["disclaimer"])
            self.assertTrue(all(i["action"] for i in r["plan"]))
        # every action text exists in all 3 languages
        for code, (cat, texts) in ACTIONS.items():
            self.assertEqual(set(texts), {"en", "pt", "es"}, code)
    def test_errors(self):
        for bad in [{"needs": ["xray"]}, {"tasks": ["flying"]}, {"lighting": "dark"},
                    {"currentFontPt": 2}, {"foreground": "yellow"}, "nope"]:
            with self.assertRaises(ValueError):
                plan(bad)
        with self.assertRaises(ValueError):
            plan(demo_profile(), "fr")
    def test_chart_deterministic(self):
        self.assertEqual(chart_svg(), chart_svg())
        self.assertIn("19.56:1", chart_svg())
        self.assertIn("21.00:1", chart_svg())
    def test_example_file(self):
        with open(os.path.join(ROOT, "exemplo/perfil.json"), encoding="utf-8") as fh:
            self.assertEqual(plan(json.load(fh))["contrast_ratio"], 4.48)

class TestServerAndI18n(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.srv.server_address[1]
        cls.thread = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
    def _get(self, path):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}") as r:
            return r.status, r.read().decode()
    def test_health_demo_and_page(self):
        status, body = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {"ok": True, "agente": "ara1138", "porta": 11380})
        status, body = self._get("/api/demo")
        self.assertEqual(json.loads(body)["recommended_font_pt"], 28)
        status, body = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("ARA 1138", body)
    def test_post_plan(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/plan",
            data=json.dumps(demo_profile()).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as r:
            data = json.loads(r.read())
        self.assertEqual(data["contrast_verdict"], "AA-large-only")
        bad = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/plan", data=b'{"needs":["x"]}',
            headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(bad)
        self.assertEqual(ctx.exception.code, 400)
    def test_trilingual_page_same_keys(self):
        for needle in ["en:{", "pt:{", "es:{", "localStorage", "ara1138-lang",
                       "ara1138-font", 'data-lang="en"', 'data-lang="pt"',
                       'data-lang="es"', 'type="range"', ":focus-visible"]:
            self.assertIn(needle, PAGE)
        dicts = {}
        for lang in ("en", "pt", "es"):
            m = re.search(lang + r":(\{.*?\})(?:,\n|\n\};)", PAGE, re.S)
            self.assertIsNotNone(m, lang)
            dicts[lang] = json.loads(m.group(1))
        self.assertEqual(set(dicts["en"]), set(dicts["pt"]))
        self.assertEqual(set(dicts["en"]), set(dicts["es"]))
        self.assertGreater(len(dicts["en"]), 50)
        for code in ACTIONS:
            self.assertIn("a_" + code, dicts["en"])
    def test_readmes(self):
        for f in ["README.md", "README.pt-BR.md", "README.es.md"]:
            with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
                txt = fh.read()
            for link in ["README.md", "README.pt-BR.md", "README.es.md",
                         "assets/demo.gif", "assets/print.png", "assets/grafico.svg",
                         "127.0.0.1:11380"]:
                self.assertIn(link, txt, f)

if __name__ == "__main__":
    unittest.main()
