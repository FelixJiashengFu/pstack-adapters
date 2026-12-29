import hashlib
import json
import re
import struct
import unittest
from zipfile import ZipFile

from build import ROOT, VERSION
from src.browser import entries
from src.platforms import HOSTS, matrix

DIST = ROOT / "dist"


class DeliveryTests(unittest.TestCase):
    def test_installation_matrix_matches_source_and_release(self):
        for path in (ROOT / "docs/platforms.md", DIST / "universal/PLATFORMS.md"):
            self.assertEqual(path.read_text(encoding="utf-8"), matrix())
        for key in HOSTS:
            self.assertIn(f"| `{key}` |", matrix())

    def test_standalone_page_and_service_worker(self):
        site = DIST / "web"
        html = (site / "index.html").read_text(encoding="utf-8")
        self.assertEqual(html, (DIST / f"pstack-browser-{VERSION}.html").read_text(encoding="utf-8"))
        self.assertNotIn("@@", html)
        self.assertNotIn("/Users/", html)
        self.assertNotIn("src=\"http", html)
        self.assertNotIn('type="module"', html)
        self.assertNotIn('innerHTML', html)
        identifiers = re.findall(r'\bid="([^"]+)"', html.split('<script')[0])
        self.assertEqual(len(identifiers), len(set(identifiers)))
        library = json.loads(html.split('id="data">')[1].split('</script>')[0])
        for item in library["items"]:
            if "note" in item:
                item["full"] = library["notes"][item.pop("note")] + item["full"]
        self.assertEqual(library["items"], list(entries(DIST / "universal")))
        for lang in (0, 1):
            samples = [item["example"][lang] for item in library["items"]]
            self.assertEqual(len(set(samples)), 84)
        self.assertEqual(set(HOSTS), {row[0] for row in library["hosts"]})
        self.assertEqual(len({item["slug"] for item in library["items"]}), 84)
        for item in library["items"]:
            for field in ("zh", "en", "full"):
                self.assertGreater(len(item[field]), 25, item["slug"])
        self.assertIn("Lauren Tan", library["license"])
        self.assertNotIn("@@HASH@@", (site / "sw.js").read_text())
        manifest = json.loads((site / "manifest.webmanifest").read_text())
        self.assertEqual(manifest["scope"], "./")
        sizes = []
        for icon in manifest["icons"]:
            file = site / icon["src"]
            self.assertTrue(file.is_file())
            if icon["type"] == "image/png":
                width, height = struct.unpack(">II", file.read_bytes()[16:24])
                self.assertEqual(icon["sizes"], f"{width}x{height}")
                sizes.append(width)
        self.assertEqual(sorted(sizes), [192, 512])

    def test_hosted_site_archive_is_exactly_the_deployed_directory(self):
        with ZipFile(DIST / f"pstack-web-{VERSION}.zip") as z:
            self.assertEqual(set(z.namelist()), {
                ".nojekyll", "icon.svg", "icon-192.png", "icon-512.png",
                "index.html", "manifest.webmanifest", "sw.js",
            })
            for name in z.namelist():
                self.assertEqual(z.read(name), (DIST / "web" / name).read_bytes())
            self.assertEqual(z.read("index.html"), (DIST / f"pstack-browser-{VERSION}.html").read_bytes())

    def test_single_skill_archive(self):
        with ZipFile(DIST / f"pstack-skill-{VERSION}.zip") as z:
            paths = {"pstack/SKILL.md", "pstack/LICENSE.md",
                     "pstack/references/roles.md", "pstack/references/skills.md",
                     "pstack/references/playbooks.md"}
            self.assertEqual(set(z.namelist()), paths)
            self.assertTrue(z.read("pstack/SKILL.md").startswith(b"---\nname: pstack\n"))
            self.assertIn(b"Lauren Tan", z.read("pstack/LICENSE.md"))
            for rel in paths:
                self.assertEqual(z.read(rel), (DIST / "skill" / rel).read_bytes())
                self.assertFalse(z.getinfo(rel).external_attr >> 16 & 0o111)
            for item in entries(DIST / "universal"):
                row = (item["slug"] + " · " + item["title"]).encode()
                self.assertIn(row, z.read("pstack/SKILL.md"))
                self.assertIn(row, z.read(f"pstack/references/{item['group']}.md"))

    def test_release_inventory(self):
        files = {p.name for p in DIST.iterdir() if p.suffix in (".html", ".zip")}
        self.assertEqual(files, {f"pstack-{target}-{VERSION}.zip"
                                 for target in ("dsh", "antigravity", "universal", "skill", "web")}
                         | {f"pstack-browser-{VERSION}.html"})
        hashes = (DIST / "SHA256SUMS").read_text().splitlines()
        self.assertEqual(len(hashes), len(files))
        for line in hashes:
            digest, name = line.split("  ")
            files.remove(name)
            self.assertEqual(digest, hashlib.sha256((DIST / name).read_bytes()).hexdigest())
        self.assertFalse(files)
