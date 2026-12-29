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
        self.assertEqual(sum(c["层级"] == "基础" for c in self.cards), 48)
        self.assertEqual(sum(c["层级"] == "精读" for c in self.cards), 72)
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
        crushes = lookup.search(self.cards, "", stage="暗恋", limit=999)
        self.assertEqual(sum(c["层级"] == "基础" for c in crushes), 8)
        self.assertEqual(len(crushes), sum(c["阶段"] == "暗恋" for c in self.cards))

    def test_deep_structure_and_coverage(self):
        deep = [c for c in self.cards if lookup.eligible(c, deep=True)]
        self.assertEqual({c["id"] for c in deep}, set(lookup.PAIRS))
        self.assertEqual(len(deep), len(lookup.CONTRASTS) * 2)
        self.assertEqual({c["阶段"] for c in deep}, set(lookup.TOPICS.values()))
        source_page = (lookup.BASE / "references/sources-deep.md").read_text(encoding="utf-8")
        manual = (lookup.BASE / "SKILL.md").read_text(encoding="utf-8")
        for group, stem in lookup.BOOKS.items():
            self.assertIn(f"](references/{stem}.md)", manual)
        for c in deep:
            with self.subTest(card=c["id"]):
                self.assertTrue(c["辨析"])
                self.assertEqual(c["阶段"], c["标签"].split()[0])
                links = re.findall(r"\]\((https://[^ )]+)\)", c["材料"])
                self.assertTrue(links)
                for url in links:
                    self.assertIn("](" + url + ")", source_page)
                self.assertNotRegex(c["材料"], "试读|分集简介|预览|剧情报道")
                self.assertNotIn("辨析", lookup.search(self.cards, c["id"], deep=True)[0])

    def test_pair_uses_anchor_and_respects_filters(self):
        for ident, (other, question) in lookup.PAIRS.items():
            with self.subTest(card=ident):
                self.assertEqual(lookup.PAIRS[other], (ident, question))
                rows = lookup.search(self.cards, ident, deep=True, pair=True)
                self.assertEqual([r["id"] for r in rows], [ident, other])
                self.assertEqual([r["对读"] for r in rows], [question, question])
                self.assertNotIn("材料", rows[0])
                self.assertNotIn("辨析", rows[1])
        pair = lookup.search(self.cards, "分手后还住在一起", deep=True, pair=True)
        self.assertEqual([r["id"] for r in pair], ["L01", "L02"])
        # The matching counterpart of I04 is a personal account in a different stage.
        for filters in ({"kind": "校园"}, {"stage": "和解"}):
            rows = lookup.search(self.cards, "I04", deep=True, pair=True, **filters)
            self.assertEqual([r["id"] for r in rows], ["I04"])
            self.assertNotIn("对读", rows[0])
        self.assertNotIn("对读", lookup.search(self.cards, "L01")[0])

    def test_scope_and_title_safety(self):
        for query in ("请回答1988 暗恋", "《未知作品》告白", "《活着》离别", "挪威的森林",
                      "那年，我们的夏天 吃醋", "B06"):
            self.assertEqual(lookup.search(self.cards, query, deep=True), [], query)
        for q, target in (("青春的恋", "I"), ("《告白哪有那麼難》", "I07"),
                          ("童话女孩的告白记", "I06"), ("《雨の日限定の顔見知り》", "J"),
                          ("《유치뽕짝 드라마》 加班送饭", "M05"), ("傲慢与偏见", "G")):
            hits = lookup.search(self.cards, q, deep=True, study=True)
            self.assertTrue(hits and hits[0]["id"].startswith(target), (q, target))
        for title in ("韩剧", "《契约同居》", "《계약동거》", "《Contractual Cohabitation》"):
            hits = lookup.search(self.cards, title, deep=True, kind="韩剧", limit=99)
            self.assertEqual({r["id"] for r in hits}, {"O01", "O02", "O03", "O04"})
        self.assertFalse(lookup.search(self.cards, "《请回答1988》", deep=True, kind="韩剧"))
        self.assertTrue(lookup.search(self.cards, "《请回答1988》", kind="韩剧"))
        for kind, groups in (("校园", "IJ"), ("小说", "GH"), ("口述", "KLN"), ("韩文剧本", "M")):
            hits = lookup.search(self.cards, "", kind=kind, deep=True, limit=999)
            self.assertEqual({r["id"][0] for r in hits}, set(groups))
        strict = {c["id"] for c in lookup.search(self.cards, "", limit=999, kind="亲历")}
        broad = {c["id"] for c in lookup.search(self.cards, "", limit=999, kind="口述", deep=True)}
        self.assertEqual(broad - strict, {"K01", "K02", "K08", "L07"})
        self.assertTrue(strict < broad)
        self.assertEqual(len(strict), 22)
        self.assertEqual(strict, {c["id"] for c in lookup.search(self.cards, "普通人的恋爱经历", limit=999)})
        self.assertFalse(lookup.search(self.cards, "真实经历", kind="韩剧"))
        self.assertTrue(all(c["id"] not in strict for c in self.cards if c["层级"] == "基础"))

    def test_deep_natural_language(self):
        scenes = {
            "暗恋同桌": "I01", "双向暗恋": "I01", "故意顺路": "I02",
            "放学一起回家": "I02", "校园吃醋": "I03", "毕业告白": "I04",
            "大学选修课": "I05", "闺蜜助攻": "I07", "高考志愿": "I08",
            "初恋要结婚了": "I09", "图书馆初遇": "J01", "昨天没来": "J02",
            "朋友以上": "J03", "两把伞": "J04", "她对谁都好": "J06",
            "冷战后道歉": "J07", "告白不回应": "K01", "想牵手": "K02",
            "匿名情书": "K03", "刚在一起就异地": "K04", "等一句晚安": "K06",
            "异地恋终于结束": "K07", "婚礼延期": "K08", "分手后合租": "L01",
            "只是室友": "L02", "迟到的礼物": "L03", "情侣AA制": "L04",
            "相亲没下文": "L05", "不办婚礼": "L06", "远嫁父母": "L07",
            "黄昏恋": "L08", "最后一次吃醋": "G07", "一点都没有安全感": "M04",
            "加班送饭": "M05", "结局回收": "M06", "求婚仪式": "M07",
            "约会出糗": "N01", "聊得来没感觉": "N02", "发错消息": "N06",
            "网友奔现": "N07", "老同学重逢": "N09", "家境悬殊": "G03",
            "破镜重圆": "H05", "前任重逢": "H06", "失恋后难过": "H07",
            "发小": "I06", "告白失败": "H02", "陪我走一段回家的路": "I02",
            "下雨没带伞": "J04", "不敢告白": "I06", "被甩了": "H07",
            "从朋友到恋人": "J03", "朋友变成恋人": "J03", "校园网恋": "N07",
            "甜甜的校园恋爱": "I01", "毕业后分手": "K04",
            "她想和我多待十分钟，偏偏刚帮我把值日做完了": "J04",
            "欢喜冤家": "O01", "嘴硬心软": "O02", "约法三章": "O03", "旧梗回收": "O04",
        }
        for query, target in scenes.items():
            with self.subTest(query=query):
                rows = lookup.search(self.cards, query, deep=True, limit=1)
                self.assertEqual([r["id"] for r in rows], [target])

    def test_cli_deep_offline(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = install.install(Path(tmp) / "本地 技能")
            script = folder / "scripts" / "lookup.py"

            def run(*args, check=True):
                return subprocess.run(
                    [sys.executable, "-X", "utf8", "-B", str(script), *args, "--json"],
                    cwd=tmp, check=check, capture_output=True, encoding="utf-8",
                )

            rows = json.loads(run("毕业告白", "--deep", "--pair", "--study").stdout)
            self.assertEqual([r["id"] for r in rows], ["I04", "K04"])
            self.assertIn("材料", rows[0])
            self.assertIn("辨析", rows[1])
            self.assertIn("对读", rows[1])
            rows = json.loads(run("--kind", "校园", "--list", "--deep").stdout)
            self.assertEqual({c["id"][0] for c in rows}, {"I", "J"})
            self.assertFalse(any("试写" in c for c in rows))
            self.assertEqual(json.loads(run("请回答1988", "--deep").stdout), [])
            self.assertEqual(run("--pair", "-n", "1", "K01", check=False).returncode, 2)

    def test_offline_example_matches_script(self):
        html = (ROOT / "examples" / "friday.html").read_text(encoding="utf-8")
        notes = (ROOT / "skills" / "galgame-romance" / "references" / "friday.md").read_text(encoding="utf-8")
        # The example can be played directly after download.
        self.assertIn("default-src 'none'", html)
        # A manual link to the text version appears only when scripting is off.
        playable = re.sub(r"<noscript>.*?</noscript>", "", html, flags=re.S)
        self.assertNotRegex(playable, r'(?i)\b(?:src|href)\s*=|https?://|\bfetch\s*\(')
        pages = json.loads(html.split('<script type="application/json" id="story">')[1].split("</script>")[0])
        reached, endings = set(), set()

        def walk(key, seen=(), choices=0):
            self.assertNotIn(key, seen)
            reached.add(key)
            page = pages[key]
            for who, words in page["lines"]:
                line = (f"**{who}**　" if who else "") + words
                self.assertIn(line, notes)
            if "end" in page:
                self.assertNotIn("choices", page)
                self.assertEqual(choices, 2)
                self.assertIn(page["end"], notes)
                self.assertNotIn(page["end"], endings)
                endings.add(page["end"])
                return
            options = page["choices"]
            self.assertIn(len(options), (1, 2))
            for label, target in options:
                self.assertIn(label, notes)
                walk(target, seen + (key,), choices + int(len(options) == 2))

        walk("start")
        self.assertEqual(reached, set(pages))
        self.assertEqual(endings, {"来找我的", "明天", "不许悔棋", "留一口"})

    def test_no_dangling_local_links(self):
        for page in ROOT.rglob("*.md"):
            if {".romance-kb", ".writing-kb"}.intersection(page.parts):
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
