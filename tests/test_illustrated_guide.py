"""Check the entry points and original illustrations a visitor sees on GitHub."""
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "docs" / "guide"
PROJECT = "https://github.com/GrowBridge-LLC/BuyOrWalk"


class IllustratedGuideTests(unittest.TestCase):
    def test_readme_pairs_the_native_wiki_with_the_repository_guide_before_setup(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        before_steps = readme.split("\n1. ", 1)[0]
        guide_urls = ("docs/guide/Home.md", f"{PROJECT}/blob/main/docs/guide/Home.md")
        for paragraph in before_steps.split("\n\n"):
            links = re.findall(r"\[([^\]\n]+)\]\(([^)\s]+)\)", paragraph)
            if any(url in guide_urls for _, url in links):
                self.assertIn(("GitHub Wiki", f"{PROJECT}/wiki"), links)
                break
        else:
            self.fail("Put the repository guide and GitHub Wiki together before the numbered setup steps.")
        offline = next(p for p in readme.split("\n\n") if "first inspection walkthrough" in p.lower())
        self.assertNotIn(f"{PROJECT}/wiki", offline)

    def test_repository_tour_names_its_guide_home_links(self):
        gallery = (GUIDE / "Screenshots.md").read_text(encoding="utf-8")
        labels = re.findall(r"\[([^\]]+)\]\(Home\.md\)", gallery)
        self.assertTrue(labels)
        for label in labels:
            with self.subTest(label=label):
                self.assertIn("guide", label.lower())
                self.assertNotIn("wiki", label.lower())

    def test_readme_opens_the_complete_tour_and_offers_offline_help(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"]({PROJECT}/wiki)", readme)
        links = re.findall(r"\]\(([^)\s]+)\)", readme)
        for page in ("docs/guide/Home.md", "docs/guide/Screenshots.md"):
            with self.subTest(page=page):
                self.assertTrue(page in links or f"{PROJECT}/blob/main/{page}" in links)
        self.assertIn("first inspection walkthrough", readme.lower())
        self.assertIn("offline", readme.lower())

    def test_readme_distinguishes_a_gauge_range_from_a_verified_limit(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()
        self.assertNotIn("each dial has its own unit, history and limit", readme)
        self.assertIn("no limit set", readme)
        self.assertIn("1,650 rpm", readme)
        self.assertIn("0–4,000 rpm", readme)

    def test_readme_explains_when_the_cleanup_choice_is_made(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()
        self.assertIn("**ask** to decide after", readme)
        self.assertIn("during onboarding", readme)
        support = (GUIDE / "Reports-and-support.md").read_text(encoding="utf-8")
        self.assertRegex(support, r"!\[Report saved[^\]]+\]\(\.\./\.\./gui/help/cleanup\.png\)")

    def test_gallery_embeds_original_images_and_has_working_chapter_links(self):
        pages = list(GUIDE.glob("*.md"))
        self.assertGreaterEqual(len(pages), 13)
        gallery = (GUIDE / "Screenshots.md").read_text(encoding="utf-8")
        figures = re.findall(r"!\[([^\]\n]+)\]\(([^)\s]+)\)", gallery)
        self.assertGreaterEqual(len({url for _, url in figures}), 10)
        self.assertIn("simulated", gallery.lower())
        for caption, url in figures:
            with self.subTest(image=url):
                path = (GUIDE / url).resolve()
                self.assertTrue(path.is_relative_to(ROOT) and path.suffix == ".png")
                self.assertTrue(path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
                self.assertTrue(caption.strip())
                if path.name == "cleanup.png":
                    self.assertIn("saved", caption.lower())
                    self.assertIn("keep", caption.lower())
        for page in pages:
            content = page.read_text(encoding="utf-8")
            for target in re.findall(r"\]\(([^)\s]+)\)", content):
                if target.startswith(("https://", "http://", "#")):
                    continue
                with self.subTest(page=page.name, target=target):
                    linked = (GUIDE / target.split("#", 1)[0]).resolve()
                    self.assertTrue(linked.is_relative_to(ROOT) and linked.is_file())

    def test_pushes_and_pull_requests_validate_the_illustrated_guide(self):
        workflow = (ROOT / ".github/workflows/public-documentation.yml").read_text(encoding="utf-8")
        for required in ("  push:\n", "  pull_request:\n", "contents: read", "test_illustrated_guide.py"):
            self.assertIn(required, workflow)
        self.assertNotIn("pull_request_target", workflow)
