"""Behaviour tests for topic selection, new articles and updates of the local skills."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "skills" / "emotion-writing" / "scripts")]
import guide
import install


class WritingGuide(unittest.TestCase):
    def test_reader_question_stays_at_the_opening(self):
        result = guide.guide("Galgame 前两句我就看不懂是干嘛的，这叙述像 AI，读者能喜欢吗")
        self.assertEqual([m["标题"] for m in result["技法"]], ["开场"])
        self.assertIsNone(result["情感线"])
        self.assertEqual(result["精读卡"], [])

    def test_topic_and_technique_are_independent(self):
        for text, method, topic in [
            ("父女讨论开店，叙述像ＡＩ", "叙述", "亲情"),
            ("母女的对白像 AI", "对白", "亲情"),
            ("两个好姐妹的台词生硬", "对白", "友情"),
            ("给女朋友表白的分支", "互动选择", "爱情"),
            ("队长落选后的长篇大纲", "情绪推进", "个人成长"),
            ("游戏里两个人一起等车，结尾太快", "节奏", None),
            ("第一次试读，读者愿意看下去吗", "试读", None),
        ]:
            with self.subTest(text=text):
                result = guide.guide(text)
                self.assertEqual([p["标题"] for p in result["技法"]], [method])
                self.assertEqual((result["情感线"] or {}).get("标题"), topic)
                self.assertFalse(result["精读卡"])

    def test_friendship_can_include_jealousy_and_exclude_romance(self):
        with patch.object(guide, "case_notes") as fetch:
            for text in ("朋友吃醋了，别写成暗恋", "只写纯友情，不要恋爱，写嫉妒",
                         "别把两个发小写成恋人，保留吃醋"):
                with self.subTest(text=text):
                    result = guide.guide(text, case="校园", pair=True)
                    self.assertEqual(result["情感线"]["标题"], "友情")
                    self.assertEqual([p["标题"] for p in result["感受"]], ["嫉妒"])
                    self.assertFalse(result["精读卡"])
            fetch.assert_not_called()

    def test_mixed_topics_and_explicit_choices(self):
        text = "友情与爱情交织的长篇，主人公既高兴又嫉妒"
        result = guide.guide(text, case="毕业告白")
        self.assertIsNone(result["情感线"])
        self.assertFalse(result["精读卡"])
        self.assertIn("多条情感线", "".join(result["提示"]))
        self.assertEqual(result["技法"][0]["标题"], "情绪推进")
        self.assertEqual([p["标题"] for p in result["感受"]], ["高兴", "嫉妒"])
        result = guide.guide(text, line="亲情", craft="试读", feelings=["心疼", "想念", "心疼"])
        self.assertEqual(result["情感线"]["标题"], "亲情")
        self.assertEqual(result["技法"][0]["标题"], "试读")
        self.assertEqual([p["标题"] for p in result["感受"]], ["心疼", "想念"])
        self.assertIsNone(guide.guide("爱情小说", line="通用")["情感线"])

    def test_feeling_does_not_establish_a_relationship(self):
        result = guide.guide("我很想念她")
        self.assertIsNone(result["情感线"])
        self.assertEqual([p["标题"] for p in result["感受"]], ["想念"])
        self.assertEqual(guide.guide("他不太高兴")["感受"], [])
        more = guide.guide("委屈、内疚和想念")
        self.assertEqual(len(more["感受"]), 2)
        self.assertIn("--feeling", "".join(more["提示"]))

    def test_qualified_case_and_no_dialogue_leakage(self):
        result = guide.guide(line="爱情", case="毕业告白", pair=True)
        self.assertEqual([p["id"] for p in result["精读卡"]], ["I04", "K04"])
        for card in result["精读卡"]:
            self.assertEqual(card["层级"], "精读")
            self.assertTrue({"写法", "回收", "失效"} <= card.keys())
            self.assertFalse({"材料", "试写"}.intersection(card))
        single = guide.guide(line="爱情", case="《青春的戀》", pair=True)
        self.assertEqual(len(single["精读卡"]), 1)
        self.assertTrue(single["精读卡"][0]["id"].startswith("I"))
        self.assertNotIn("对读", single["精读卡"][0])
        missing = guide.guide(line="爱情", case="《请回答1988》", pair=True)
        self.assertFalse(missing["精读卡"])
        self.assertIn("没有符合条件的精读卡", "".join(missing["提示"]))

    def test_unknown_terms_and_invalid_flags(self):
        self.assertTrue(guide.guide("一盒玻璃珠")["提示"])
        for kwargs in ({"line": "不存在"}, {"craft": "不存在"}, {"feelings": ["不存在"]},
                       {"pair": True}, {"line": "爱情", "case": "  "}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                guide.guide(**kwargs)

    def test_index_includes_every_topic_page(self):
        entry = (guide.BASE / "SKILL.md").read_text(encoding="utf-8")
        expected = {"技法": {"开场", "叙述", "对白", "情绪推进", "节奏", "互动选择", "试读"},
                    "情感线": {"友情", "亲情", "爱情", "个人成长"},
                    "感受": {"高兴", "难堪", "内疚", "嫉妒", "失落", "想念", "安心", "心疼", "委屈", "不安"}}
        for group, pages in guide.catalog().items():
            self.assertTrue(expected[group] <= {p["标题"] for p in pages})
            for page in pages:
                self.assertNotIn("正文", page)
                self.assertIn("(" + page["路径"] + ")", entry)

    def test_new_page_is_discoverable_without_running_its_companion(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve() / "emotion-writing"
            folder = base / "references" / "craft"
            folder.mkdir(parents=True)
            page = folder / "许多人.md"
            page.write_text("# 群像\n检索词｜多人同场 群戏\n配套技能｜cast-writing\n\n先看谁想散会。",
                            encoding="utf-8-sig")
            new = guide.guide("多人同场时有人没有存在感", base=base)["技法"][0]
            self.assertEqual(new["标题"], "群像")
            self.assertFalse(new["已安装"])
            sibling = base.parent / "cast-writing"
            sibling.mkdir()
            (sibling / "SKILL.md").write_text("示例", encoding="utf-8")
            with patch.object(guide.subprocess, "run") as runner:
                self.assertTrue(guide.catalog(base)["技法"][0]["已安装"])
                self.assertEqual(guide.guide("群戏", base=base)["技法"][0]["正文"], "先看谁想散会。")
                runner.assert_not_called()
            shutil.copyfile(page, folder / "重复.md")
            with self.assertRaisesRegex(ValueError, "标题重复"):
                guide.catalog(base)

    def test_bad_headers_point_to_the_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            folder = root / "references" / "feelings"
            folder.mkdir(parents=True)
            page = folder / "new.md"
            for header in ("# 通用\n检索词｜示例", "# 名称", "# 名称\n检索词｜示例\n配套技能｜../x",
                           "# 名称\n检索词｜示例\n检索词｜示例", "没有标题"):
                page.write_text(header + "\n\n正文", encoding="utf-8")
                with self.subTest(header=header), self.assertRaisesRegex(ValueError, "new.md"):
                    guide.catalog(root)

    def test_general_skill_can_be_used_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve() / "emotion-writing"
            shutil.copytree(guide.BASE, base)
            result = guide.guide("心疼", line="爱情", craft="节奏", case="毕业告白", base=base)
            self.assertFalse(result["精读卡"])
            self.assertFalse(result["情感线"]["已安装"])
            self.assertTrue(result["技法"] and result["感受"])
            self.assertIn("未找到", "".join(result["提示"]))


class BundleInstallation(unittest.TestCase):
    def test_cli_in_another_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve() / "新 用户"
            targets, backup = install.install_bundle(home)
            self.assertIsNone(backup)
            self.assertEqual({p.name for p in targets}, set(install.NAMES))
            script = home / "skills" / "emotion-writing" / "scripts" / "guide.py"

            def run(*args):
                return subprocess.run([sys.executable, "-X", "utf8", "-B", str(script), *args],
                                      cwd=tmp, capture_output=True, check=True,
                                      encoding="utf-8").stdout

            listing = json.loads(run("--list", "--json"))
            self.assertIn("爱情", [p["标题"] for p in listing["情感线"] if p.get("已安装")])
            mixed = json.loads(run("--line", "友情", "--craft", "对白", "--feeling", "高兴",
                                   "--feeling", "嫉妒", "--json"))
            self.assertEqual([p["标题"] for p in mixed["感受"]], ["高兴", "嫉妒"])
            self.assertIn("技法 · 开场", run("开头看不懂", "--line", "通用"))
            pair = run("--line", "爱情", "--case", "毕业告白", "--pair")
            self.assertIn("I04", pair)
            self.assertIn("K04", pair)
            self.assertIn("对读｜", pair)
            self.assertNotIn("试写｜", pair)

    def test_previous_install_preserved_on_conflict_then_backed_up(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            root = home / "skills"
            old = root / "galgame-romance"
            old.mkdir(parents=True)
            (old / "my.md").write_bytes(b"old-version")
            (root / "other").mkdir()
            (root / "other" / "note").write_bytes(b"untouched")
            with self.assertRaises(FileExistsError):
                install.install_bundle(home)
            self.assertFalse((root / "emotion-writing").exists())
            self.assertEqual((old / "my.md").read_bytes(), b"old-version")
            targets, backup = install.install_bundle(home, update=True)
            self.assertEqual(backup.parent, home / "skill-backups")
            self.assertEqual((backup / old.name / "my.md").read_bytes(), b"old-version")
            self.assertTrue(all((target / "SKILL.md").is_file() for target in targets))
            self.assertEqual((root / "other" / "note").read_bytes(), b"untouched")

    def test_failed_replacement_restores_both_skills(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            root = home / "skills"
            for name in install.NAMES:
                location = root / name
                location.mkdir(parents=True)
                (location / "my.md").write_text(name, encoding="utf-8")
            rename = Path.rename

            def fail_last_move(source, target):
                if source.parent.name.startswith(".install-writing-") and target == root / install.NAMES[-1]:
                    raise OSError("test failure")
                return rename(source, target)

            with patch.object(Path, "rename", fail_last_move), self.assertRaisesRegex(OSError, "test failure"):
                install.install_bundle(home, update=True)
            for name in install.NAMES:
                self.assertEqual((root / name / "my.md").read_text(encoding="utf-8"), name)
                self.assertFalse((root / name / "SKILL.md").exists())


if __name__ == "__main__":
    unittest.main()
