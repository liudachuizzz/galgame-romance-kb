"""Run with python -X utf8 -m unittest discover -s tests -v."""
from pathlib import Path
import json
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "skills" / "galgame-romance" / "scripts")]
import install
import lookup


class KnowledgeBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards = lookup.load_cards()

    def test_valid_shapes_and_sources(self):
        self.assertEqual(len(self.cards), 48)
        self.assertEqual({c["id"] for c in self.cards}, set(lookup.CUES))
        for c in self.cards:
            with self.subTest(card=c["id"]):
                self.assertRegex(c["材料"], r"\[.+?\]\(https://[^ )]+\)")
                self.assertEqual(lookup.search(self.cards, c["id"])[0]["id"], c["id"])
                self.assertEqual(lookup.search(self.cards, c["id"], study=True), [c])
        for key in ("试写", "回收"):
            self.assertEqual(len({c[key] for c in self.cards}), len(self.cards))

    def test_scene_search(self):
        questions = {
            "他们是怎么认识的，第一次见面是她主动求助": "A01",
            "青梅竹马怎样从朋友变成恋人": "A06",
            "两人总爱互怼，怎么写出好感": "A08",
            "怎么写一个玩笑带过的告白": "B05",
            "女主看到他和别人约会，很吃醋": "B06",
            "旧恋人 有点酸 不好意思承认": "B06",
            "分支 旧选择 兑现": "F07",
            "怎样让女主发现那次随口一提的小事，他居然记得": "C01",
            "她今天不开心，不想听大道理": "C03",
            "来一点没有大事件的轻松日常": "C06",
            "我知道错了但低不下头，想道歉": "D02",
            "我明明是为了你好，却越权了": "D05",
            "发完短信她一直不理我": "D07",
            "分手后还会下意识买两张票": "E01",
            "现实原因导致的和平分手，别写车祸": "E07",
            "前任见面后帮了我，却不跟我说话": "F01",
            "误会解开后怎么认错": "F03",
            "想写破镜重圆，两个人都有变化": "F06",
            "结局怎样回收前文的玩家选择": "F07",
        }
        for query, target in questions.items():
            with self.subTest(query=query):
                rows = lookup.search(self.cards, query, limit=1)
                self.assertEqual([r["id"] for r in rows], [target])

    def test_study_and_default(self):
        for work in ("劝导", "傲慢与偏见", "活着", "挪威的森林", "请回答1988",
                     "那年，我们的夏天", "我的解放日志", "二十五，二十一", "爱的迫降",
                     "CLANNAD", "Summer Pockets", "白色相簿2", "Caplan", "Perasa"):
            with self.subTest(work=work):
                hits = lookup.search(self.cards, work, study=True)
                self.assertTrue(hits)
                self.assertIn(work, hits[0]["材料"])
                self.assertNotIn("材料", lookup.search(self.cards, work)[0])
        self.assertEqual(lookup.search(self.cards, "数据库故障排查"), [])
        self.assertEqual(lookup.search(self.cards, "吃醋", stage="初遇"), [])
        self.assertEqual(len(lookup.search(self.cards, "", stage="暗恋", limit=20)), 8)

    def test_no_dangling_local_links(self):
        for page in ROOT.rglob("*.md"):
            if ".romance-kb" in page.parts:
                continue
            for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
                if "://" not in link:
                    self.assertTrue((page.parent / link.split("#")[0]).is_file(), (page, link))

    def test_install_and_run_outside_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = install.install(Path(tmp) / "新 用户")
            with self.assertRaises(FileExistsError):
                install.install(folder.parents[1])
            script = folder / "scripts" / "lookup.py"
            result = subprocess.run([sys.executable, "-X", "utf8", str(script), "吃醋", "--json", "-n", "1"],
                                    cwd=tmp, check=True, capture_output=True, encoding="utf-8")
            self.assertEqual(json.loads(result.stdout)[0]["id"], "B06")


if __name__ == "__main__":
    unittest.main()
