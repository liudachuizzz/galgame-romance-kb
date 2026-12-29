"""Retrieve a few Chinese romance craft notes. Standard library only, no network."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
BOOKS = {
    "A": "meeting", "B": "signals", "C": "intimacy",
    "D": "conflict", "E": "parting", "F": "repair",
}
TOPICS = {
    "A": "初遇", "B": "暗恋", "C": "热恋", "D": "争吵", "E": "离别", "F": "和解",
}
KEYS = ("标签", "材料", "写法", "试写", "回收", "失效")
# Match concrete descriptions that writers use when they don't know the card title.
CUES = {
    "A01": "初次见面 初次相识 第一次见 找借口认识 初遇 求助 怎么认识 认识女主 初见 邂逅",
    "A02": "坏印象 第一印象很差 看不顺眼 得罪她 互相讨厌",
    "A03": "输掉比赛 落榜 考砸 淘汰 落选 输了比赛",
    "A04": "工作时的反差 认真的样子 专业的一面 认真起来",
    "A05": "群像 三人组 三人行 共同奋斗 三个人",
    "A06": "慢热 朋友变恋人 日久生情 朋友变成恋人 自然而然 顺路 通勤",
    "A07": "尊重隐私 不想说的秘密 好奇心 不愿透露",
    "A08": "欢喜冤家 斗嘴 拌嘴 互怼 接梗 嘴上不饶人",
    "B01": "玩家知道 主角不知道 偷听 偶然得知 知情 信息差 日记",
    "B02": "暗恋送礼 圣诞 送礼 记住细节 小心思 特别待遇",
    "B03": "报喜 好消息 喜悦 分享 喜欢上谁",
    "B04": "暧昧拉扯 想多待 独处 再待一会 舍不得走 一起回家 放学 暧昧期",
    "B05": "玩笑带过 开玩笑 玩笑 表白又撤回 说了又不敢承认 不敢告白 真心话大冒险",
    "B06": "吃醋 醋意 酸溜溜 有点酸 心里发酸 嫉妒 和别人约会 拈酸 吃味",
    "B07": "友达以上 约会吗 单独约 两个人去 是不是约会",
    "B08": "认不出 认出来 久别 旧绰号",
    "C01": "记住我的喜好 随口一提 记住偏好 上台前 加油 安慰方式 被记住 她居然记得 别鼓励我",
    "C02": "小纸条 报平安 温馨 同居日常 生活气 老夫老妻 甜甜的日常",
    "C03": "情绪低落 难过 工作很累 安慰她 陪着她 不开心 崩溃 很累 心情不好",
    "C04": "累了 分担 提东西 逞强 照顾她",
    "C05": "情绪垃圾桶 倾诉 接电话 回电 没空听",
    "C06": "打情骂俏 打闹 撒糖 无聊 无所事事 轻松日常 发糖 腻歪",
    "C07": "公开关系 公开恋情 地下恋 昵称 称呼改了 当众叫",
    "C08": "事业支持 署名 尊重她的事业",
    "D01": "表白失败 告白失败 被拒 伤自尊 伤人 自以为是",
    "D02": "道歉说不出口 不肯低头 低不下头 嘴硬 认错 道歉短信",
    "D03": "吵架 争吵 吵起来 大吵 争执 吵了一架 有理说不清 解释不清",
    "D04": "玩笑过火 玩笑开大了 拿我开玩笑 别人面前 当众出丑",
    "D05": "为了你好 为你好 自作主张 干涉 擅自 越权 包办 控制欲",
    "D06": "三角恋 三角关系 修罗场 旧爱 白月光 两个都喜欢 脚踏两条船",
    "D07": "已读不回 不回消息 没回消息 不理我 不联系 冷战 失联 不理人",
    "D08": "总加班 异地恋 没时间 加班 事业和爱情 失约 忙工作 太忙",
    "E01": "失恋后 分手后 后劲 空落落 戒不掉 习惯性 下意识 人已经不在 虐心",
    "E02": "定时短信 预设留言 定时消息 远距离 断联",
    "E03": "错过报喜 没法分享 好消息无人分享 缺席 遗憾",
    "E04": "触景生情 闪回 气味 熟悉的声音 怀旧 回忆杀",
    "E05": "去世 生离死别 丧亲 悼念 逝去 亲人 离世 祭奠",
    "E06": "太迟 迟到的告白 错过 多年暗恋 遗憾结局 爱而不得",
    "E07": "和平分手 体面分手 体面地分手 相爱却分开 现实原因 分手 BE 坏结局 悲剧结局",
    "E08": "毕业季 暑假结束 夏天结束 倒计时 毕业 离别 最后一天",
    "F01": "余情未了 亲近又疏远 在乎却 冷淡又关心 前任还 旧情未了 克制重逢 帮了我 不跟我说话 躲着我 暗中帮 忍不住帮",
    "F02": "破冰 久别重逢 重逢 见到前任 前任重逢 分手后重逢 重遇 重逢尴尬",
    "F03": "解开误会 消除误会 误会解开 发现真相 澄清 冤枉 道歉",
    "F04": "第二次告白 拒绝后 再次表白 表白成功 求婚 再问一次",
    "F05": "原谅 和解 和好 修复信任 吵架后 冷战后 重建信任",
    "F06": "破镜重圆 复合 重新认识 重新开始 前任变了",
    "F07": "回收选项 伏笔回收 回收伏笔 回收前文 当初的选择 玩家以前 分支回收 回收选择 首尾呼应 旧选择 兑现选项 之前的选择 以前选过",
    "F08": "甜结局 好结局 大团圆 HE 终于告白 确认关系 双向奔赴 幸福结局",
}


def normalize(s):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", s).casefold())


def load_cards():
    cards = []
    for group, stem in BOOKS.items():
        path = BASE / "references" / (stem + ".md")
        content = path.read_text(encoding="utf-8-sig")
        for block in re.split(r"(?m)^## ", content)[1:]:
            head, _, body = block.partition("\n")
            ident, name = head.strip().split(" ", 1)
            parts = [line[2:].split("｜", 1) for line in body.splitlines() if line.startswith("- ")]
            fields = dict(parts)
            if (not re.fullmatch(group + r"\d{2}", ident) or not name or
                    len(parts) != len(KEYS) or set(fields) != set(KEYS) or not all(fields.values())):
                raise ValueError(f"条目格式有误 {path.name} {ident}")
            cards.append({"id": ident, "标题": name, "阶段": TOPICS[group], **fields})
    if len(cards) != len({row["id"] for row in cards}):
        raise ValueError("条目编号重复")
    return cards


def match(query, card):
    def hits(phrases, weight):
        return max((weight * min(5, len(word)) for word in phrases if word in query), default=0)

    ident = card["id"]
    if query == ident.lower():
        return 1000
    tags = normalize_words(card["标签"])
    cues = normalize_words(CUES.get(ident, ""))
    title = normalize(card["标题"])
    source = normalize(" ".join(re.findall(r"\[([^\]]+) · .*?\]\(", card["材料"])))
    works = re.findall(r"《([^》]+)》|([a-z]+)夫妇", source)
    books = [a or b for a, b in works]
    if "summerpocketsreflectionblue" in books:
        books.append("summerpockets")
    if "白色相簿2" in books:
        books.append("白色相簿")
    # A named reference should outrank even a very specific cue in another work.
    score = max(hits(cues, 7), hits(tags, 5)) + hits(books, 32)
    if title in query:
        score += 80
    if score:
        score += 3 * sum(t in query for t in set(tags))
        score += 2 * (normalize(card["阶段"]) in query)
        score += 3 * sum(t in query for t in set(cues) - set(tags))
    return score


def normalize_words(words):
    return [normalize(s) for s in words.split()]


def search(cards, query, stage=None, limit=3, study=False):
    q = normalize(query)
    results = []
    for card in cards:
        if stage and card["阶段"] != stage:
            continue
        score = match(q, card) if q else int(bool(stage))
        if score:
            fields = {k: v for k, v in card.items() if study or k != "材料"}
            results.append((score, fields))
    results.sort(key=lambda item: (-item[0], item[1]["id"]))
    return [fields for _, fields in results[:limit]]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="*", help="简短情境、作品名或编号")
    parser.add_argument("--stage", choices=TOPICS.values(), help="限定主题")
    parser.add_argument("-n", "--limit", type=int, default=3, help="最多几条")
    parser.add_argument("--study", action="store_true", help="显示作品梗概和来源，可能有剧透")
    parser.add_argument("--json", action="store_true", help="以 JSON 数组输出")
    parser.add_argument("--list", action="store_true", help="列出标题")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("条数应为正整数")
    cards = load_cards()
    query = " ".join(args.query).strip()
    if args.list:
        rows = [{k: card[k] for k in ("id", "标题", "阶段", "标签")} for card in cards
                if not args.stage or card["阶段"] == args.stage]
    elif query or args.stage:
        rows = search(cards, query, args.stage, args.limit, args.study)
    else:
        parser.error("请给出情境、--stage 或 --list")
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    elif not rows:
        print("未匹配。试试更具体的关系或动作，或用 --list 查看标题。")
    else:
        for row in rows:
            print("##", row["id"], row["标题"], "·", row["阶段"])
            for key in KEYS:
                if key in row:
                    print(f"- {key}｜{row[key]}")
            print()


if __name__ == "__main__":
    main()
