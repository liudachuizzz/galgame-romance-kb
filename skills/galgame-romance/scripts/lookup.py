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
# Primary-source pages mix multiple stages. A–F retain their historic index.
DEEP = {
    "G": ("austen", "小说"), "H": ("longform", "小说"),
    "I": ("campus", "校园"), "J": ("rain", "校园"),
    "K": ("recollections", "口述"), "L": ("household", "口述"),
    "M": ("korean", "韩文剧本"), "N": ("interviews", "口述"),
    "O": ("webdrama", "韩剧"),
}
BOOKS.update({group: data[0] for group, data in DEEP.items()})
KINDS = ("校园", "小说", "韩文剧本", "口述", "亲历", "韩剧", "游戏")
CORE = ("标签", "材料", "写法", "试写", "回收", "失效")
KEYS = ("标签", "材料", "辨析", "写法", "试写", "回收", "失效")
# Only the identified interview or first-person account, no classroom or news retellings.
INDIRECT = {"K01", "K02", "K08", "L07"}
# Exact requests for a collection can also be used without a story keyword.
COLLECTIONS = {
    "真实经历": "亲历", "普通人恋爱": "亲历", "普通人的恋爱": "亲历",
    "普通人的恋爱经历": "亲历", "恋爱亲历": "亲历", "恋爱经历": "亲历",
    "真实恋爱经历": "亲历", "真实的恋爱经历": "亲历", "普通人真实的恋爱经历": "亲历",
    "校园小说": "校园", "校园言情小说": "校园", "校园网文": "校园",
    "韩剧": "韩剧", "韩国网剧": "韩剧", "韩国短网剧": "韩剧", "韩文剧本": "韩文剧本",
}
SOURCE_ALIASES = {
    "《계약 동거》": ("契约同居", "契約同居", "Contractual Cohabitation", "계약동거"),
    "《青春的戀》": ("青春的恋",),
    "《校園愛情物語：珍珠鮮奶茶的甜蜜滋味》": ("校园爱情物语", "珍珠鲜奶茶", "珍珠鮮奶茶"),
    "《童話女孩的告白記》": ("童话女孩的告白记",),
    "《告白哪有那麼難》": ("告白哪有那么难",),
    "《別人故事裡的女主角》": ("别人故事里的女主角",),
    "《雨の日限定の顔見知り》": ("雨日限定的熟人",),
    "《借伞与备用伞》": ("学校一の美少女がなぜか雨のたびに傘を忘れて借りに来るので、傘を２本用意したらめちゃくちゃ睨まれた件について",),
    "《同班女生与误会》": ("距離が近い同じクラスの女子に、ワンチャン片想いが成就するかもなんて夢見た勘違い男子高校生の末路",),
    "《如果這八年來我有鼓起勇氣，我們是否不會是兩條平行線》": ("如果这八年来我有鼓起勇气",),
    "《老年人“黄昏难恋”》": ("黄昏难恋",),
    "《5年相亲50次的女海归》": ("5年相亲50次",),
    "《유치뽕짝 드라마》": ("韩文原创剧本", "韩文网剧本"),
    "《Summer Pockets REFLECTION BLUE》": ("Summer Pockets",),
    "《白色相簿2》": ("白色相簿",),
}
# A study question connects two possible readings, without claiming a diagnosis.
CONTRASTS = (
    ("G01", "N01", "当事人最想遮住的窘态，旁人记住的是哪一处？"),
    ("G02", "H06", "他人好评与眼前的选择，哪一条足以改变判断？"),
    ("G03", "M09", "亲属与伴侣的联系，何时开始可以绕开主角？"),
    ("G04", "K03", "传话人知道多少，又得到过什么授权？"),
    ("G05", "M08", "早先的夸奖或约定，在冲突里还成立吗？"),
    ("G06", "M07", "同一个词，两人各自以为对方在说什么？"),
    ("G07", "J02", "空位和缺席能说明有人等过，能说明约好了吗？"),
    ("G08", "J07", "声音传到了哪里，谁只听到了半句？"),
    ("H01", "J06", "她对谁都这样吗，什么细节能帮玩家分辨？"),
    ("H02", "K02", "对方已经拒绝的是哪件事，哪些普通活动还能继续？"),
    ("H03", "L08", "亲近的人选择分开使用空间，分别在保护什么？"),
    ("H04", "L06", "长辈想保护孩子，还是还在回应自己的过去？"),
    ("H05", "I08", "谁能替谁选择未来，后来有机会再问吗？"),
    ("H07", "M05", "说得头头是道的人，真的听见了哪句话？"),
    ("H08", "N09", "比起当年没做成的事，今天有什么能做？"),
    ("I01", "N03", "同一刻分别留下了什么记忆，玩家比角色多知道什么？"),
    ("I02", "N05", "想再见一面的人选择隐藏还是明说？"),
    ("I03", "M04", "看见的那一秒，遗漏了对方此前哪段经历？"),
    ("I04", "K04", "告白之后，明天还有什么具体的相处安排？"),
    ("I05", "M03", "接受帮助和得到自己作主的机会，角色想要哪个？"),
    ("I06", "K01", "话一旦说出口，谁愿意接住，谁只接住了次要的部分？"),
    ("I07", "M01", "朋友帮忙到哪一步该停？"),
    ("I09", "K06", "一段已经结束的关系，还容得下什么感受？"),
    ("J01", "N07", "两人早已习惯的是什么，见面后还陌生的是什么？"),
    ("J03", "M02", "换个叫法是在靠近，还是在划定距离？"),
    ("J04", "K07", "旧的见面理由消失了，两个人还愿意做什么？"),
    ("J05", "N02", "两人都高兴，关于下一步却有哪些不同理解？"),
    ("K05", "L05", "联系中断以前能核实什么，之后哪些只是单方猜测？"),
    ("K08", "M06", "把以前的方式再做一次，哪一处变化会被对方认出来？"),
    ("L01", "L02", "还住在一起，是有人想复合，还是只剩下室友间的关照？"),
    ("L03", "L04", "算清这笔钱，是想留住两人之间的事，还是想结束？"),
    ("L07", "N10", "家庭关系改变后，有谁也要重新安排自己的生活？"),
    ("M10", "N04", "突发事件过去后，两个人靠什么继续相处？"),
    ("N06", "N08", "谁先把普通联系变成了例外，对方能看出来吗？"),
    ("O01", "O03", "两人争的是同一个位置，还是各自从家里带过来的习惯？"),
    ("O02", "O04", "拿掉一句玩笑再说回来，改变的是对人的了解，还是输掉的代价？"),
)
PAIRS = {a: (b, question) for left, right, question in CONTRASTS
         for a, b in ((left, right), (right, left))}
# Match concrete descriptions that writers use when they don't know the card title.
CUES = {
    "A01": "初次见面 初次相识 第一次见面 第一次见 找借口认识 初遇 求助 怎么认识 认识女主 初见 邂逅",
    "A02": "坏印象 第一印象很差 看不顺眼 得罪她 互相讨厌",
    "A03": "输掉比赛 落榜 考砸 淘汰 落选 输了比赛",
    "A04": "工作时的反差 认真的样子 专业的一面 认真起来",
    "A05": "群像 三人组 三人行 共同奋斗 三个人",
    "A06": "慢热 从朋友变成恋人 朋友变恋人 日久生情 朋友变成恋人 自然而然 顺路 通勤",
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
    "C03": "情绪低落 难过 工作很累 安慰她 陪着她 不开心 不想听大道理 崩溃 很累 心情不好",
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
    "D07": "已读不回 不回消息 没回消息 不理我 不联系 冷战 失联 不理人 短信 一直不理我",
    "D08": "总加班 异地恋 没时间 加班 事业和爱情 失约 忙工作 太忙",
    "E01": "失恋后 分手后 后劲 空落落 戒不掉 习惯性 下意识 下意识买 买两张票 人已经不在 虐心",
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
    "F06": "破镜重圆 复合 重新认识 重新开始 前任变了 两个人都有变化 两个人都变了",
    "F07": "回收选项 伏笔回收 回收伏笔 回收前文 当初的选择 玩家以前 分支回收 回收选择 首尾呼应 旧选择 兑现选项 之前的选择 以前选过",
    "F08": "甜结局 好结局 大团圆 HE 终于告白 确认关系 双向奔赴 幸福结局",
    "G01": "出糗 狼狈 护着她 取笑她 被人笑话 丢人 第一眼心动 一见钟情 取笑 起哄 丢人现眼 社死 看不顺眼",
    "G02": "打听他 别人眼里的他 开始改观 对他改观 口碑 信任重建 重新认识他 耳听为虚 口碑改变 暗中打听",
    "G03": "家境悬殊 嫌贫爱富 看不起我家 不嫌弃 家庭背景",
    "G04": "父母阻拦 阻止恋爱 朋友传话 口是心非 回绝别人 不敢确认 没有拒绝 传话筒 给我希望",
    "G05": "我夸过她 她太能干 固执己见 太要强 不肯放弃 说到做到 性格反差 逞强受伤",
    "G06": "各说各话 理解不同 三观不同 同一个词 聊不到一起",
    "G07": "没坐成 坐我旁边 让座 占座 自习室 被打断 空椅子 嫉妒 心里发酸 空座位 被抢 打岔 吃味 让给别人",
    "G08": "音效 偷听到 无意中听见 听见告白 隔墙 侧面告白 偷听告白 偷听到表白 不敢亲口 开口之前",
    "H01": "他没看出来 看不出喜欢 不露声色 对谁都客气 看不出好感 不会表现 不会表达 心意被误解 不显山露水",
    "H02": "告白失败 暗恋被拒 婉拒告白 告白被拒 追她被拒 追他被拒 表白被拒绝 怎么拒绝 表白被拒 说了不 追求者纠缠 拒绝求婚 被迫相亲 拒绝以后 尊重拒绝 被拒后 表白失败 拒绝之后 追求失败 明确拒绝",
    "H03": "需要空间 私人空间 两个人住 想一个人待着 保持距离 分开睡 同居日常 生活空间 个人空间 不想被打扰",
    "H04": "父母婚姻 门当户对 婚前担心 尊重对方 父亲反对 家庭反对 见岳父 爸爸不同意 家长不放心",
    "H05": "分手是对的 没有后悔 当初分手 反对婚事 听父母的话 破镜重圆 重圆 复合后 和好如初 旧情复燃 破镜能否重圆",
    "H06": "嘴上冷淡 最信得过 余怒 生气当成不爱 说话刻薄 重逢 重逢尴尬 前任还会帮忙 分手后重逢 在乎却冷淡 不肯承认",
    "H07": "被甩 刚失恋 失恋了 安慰失恋的朋友 不知道怎么安慰 安慰一下 分手后难过 劝别人 劝朋友 劝得了别人 自己做不到 反过来安慰 陪失恋 情绪低落 难过 不开心 失恋后 安慰她 安慰他 悲伤 陪着 倾诉",
    "H08": "本来可以 如果那时 如果当年 本可以早点 更早一点 遗憾复合 太迟了 迟来的告白 错过很多年 没能在一起 复合后悔",
    "I01": "校园恋爱 校园言情 校园网文 同桌恋爱 校园甜文 纯爱校园 校园纯爱 双向暗恋 双向单恋 互相喜欢 视角切换 双视角暗恋 互相暗恋 谁先喜欢 暗恋同桌 同桌 暗恋同班 同班同学 暗恋同班同学 同桌暗恋 校园暗恋 互相暗恋却不知道 相互暗恋 暗恋彼此 双向奔赴",
    "I02": "多待一会 想多待 陪我走 走一段回家的路 送她回家 送他回家 一起回家 放学路上 上下学 假装路过 装作路过 送我回家 等我放学 走一段路 一起放学 装作顺路 假装偶遇 等她放学 走慢点 同行 换课表 放学后 顺路 故意顺路 暗恋同学 制造偶遇 喜欢的人一起回家 假装顺路 同路 放学一起回家 绕路 心机 假装巧合 伪装巧合",
    "I03": "青梅吃醋 看到她跟别人 看见他和别人 误会是情敌 校园吃醋 误会他有女朋友 以为是她男友 两个人互相吃醋 吃醋的误会 生闷气",
    "I04": "毕业告白 毕业表白 考完表白 考完再说 毕业再说 放榜 毕业那天 临毕业 重新告白 高考结束 毕业典礼表白 双向奔赴 好结局 HE",
    "I05": "选修课 期末报告 回请对方 轮到我请 拒绝帮助 大学慢热 心动小事 照顾别人 课程小组 还人情 被拒绝帮忙",
    "I06": "不敢告白 说不出喜欢 发小 小时候就喜欢 告白前一刻 临别前表白 叫住他 叫住她 欲言又止 临走告白 临走表白 话说不出口 暗恋青梅 告白前 叫她等一下 告白成功 表白成功 开不了口",
    "I07": "闺蜜助攻 朋友帮忙告白 社恐告白 告白翻车 搞笑表白 紧张得说不出话 恋爱喜剧 轻喜剧 尴尬告白 高中告白 社恐表白 朋友起哄",
    "I08": "高考志愿 志愿填报 考去不同城市 南北 毕业分开 毕业异地 错过的同桌 毕业 高考后 志愿 异地分手 现实分开 分手原因 各奔东西 和平分手 BE 虐心",
    "I09": "前任结婚 前任要结婚了 前任订婚 收到请帖 初恋结婚 初恋要结婚了 初恋订婚 初恋要结婚 前任结婚了 喜帖 分手多年 结婚请柬 走不出来 被落下 心有不甘",
    "J01": "安静陪伴 无声陪伴 没话说 不说话 陪我坐一会 一起看书 不说话也 沉默的陪伴 无对白 图书馆 雨天相遇 安静相处 图书馆初遇 安静的日常 无声 初遇陌生人 图书馆暗恋 图书馆相遇 互动很少",
    "J02": "她没来 他没来 昨天没来 说好没说好 缺席一次 下雨才见 惦记我 等一个人 缺了一天 发现她没来 记得我 喜欢却没约 不知道名字",
    "J03": "从朋友到恋人 朋友成为恋人 朋友成恋人 朋友变成恋人 友情变爱情 友情变成爱情 好友变情侣 朋友变情侣 朋友转恋人 饭搭子 只是朋友 熟人 被当成朋友 只是同学 朋友这两个字 友达以上 恋人未满 朋友以上 朋友变恋人 不敢承认喜欢 朋友之上",
    "J04": "下雨没带伞 没带伞 借把伞 打一把伞 撑同一把伞 同一把伞 借口没了 失去借口 帮倒忙 没有借口 见面的借口 帮她值日 多待十分钟 多留十分钟 忘带伞 一把伞 同撑一把伞 两把伞 带了备用 放学借口 木头 直男 木头男主 迟钝男主 放学下雨 只有一把伞 共用一把伞 雨中",
    "J05": "男主迟钝 告白听错 天然呆 没听懂告白 以为听懂 反向理解 喜剧误会 喜欢却没懂 误会表白 笨蛋情侣",
    "J06": "她对谁都好 以为自己特别 自作多情 对所有人都好 习惯暴露 小习惯 记得细节 记住小事 她居然记得 记住偏好 对谁都好 对每个人都很好",
    "J07": "只听到一半 话没听完 没听见后半句 躲了一个月 避开她 解开绯闻 冷战后道歉 冷战后 和好 误会 误会解开 道歉 说清误会 不理我 逃避 冷战很久 分开后道歉 误听",
    "K01": "没接住告白 表白没回应 告白不回应 装没看见 只回一半 只回了 已读不回 不回消息 只回一句 话题转移 表白后装傻 表白被岔开",
    "K02": "想牵她的手 想牵手 牵手被拒 暖手 取暖 只想靠近 牵手 手冷 肢体接触 试探靠近 掌心",
    "K03": "想写一封情书 不敢把信给她 情书没寄出去 匿名情书 匿名礼物 忘了署名 暗恋八年 没有署名 没送出去 暗恋很久 多年暗恋 不敢表白 朋友递情书",
    "K04": "毕业后分手 毕业分手 现实原因分手 现实分手 临近毕业 刚在一起就异地 毕业就异地 毕业后异地 没有名分 不了了之 毕业后异地恋 异地恋分手 毕业即分手 旅行时情侣 不敢公开",
    "K05": "买票没买成 谁也没提 没有下文 暧昧期失约 约好见面 鸽了 聊了很久没见 等他主动 异地失约 失约 聊暧昧 暧昧不清",
    "K06": "晚安电话 等一句晚安 视频睡着 在一起过 互道晚安 后来分手了 分手后回忆 有过甜蜜 异地恋晚安 想念她 分开后回想",
    "K07": "结束异地 终于同城 搬到一起 异地结束 不用赶车 同一座城市 异地恋终于结束 结束异地恋 结束了异地 异地恋结束 同城恋爱 异地恋修成正果 异地团聚 终于不用异地 异地恋见面 异地恋重逢",
    "K08": "婚礼延期 固定日子 见一面 倒休 纪念日见面 特殊日期 忙工作没时间 没时间见面 纪念日错过 婚期改了",
    "L01": "分手合租 分手后还住一起 分手后还住在一起 分手后继续合租 分手后还是室友 想挽回 分手后还 分手后住一起 分手后还一起住 分手后合租 分手还同居 继续同居 前任同住 前任同居 同居分手 分手后还在一起合租 惯性 习惯性",
    "L02": "只是室友 分手后做室友 还住在一起但不想复合 分手后家务 做回室友 放下前任 只是朋友了 已经放下 合租前任 只是合租 分手后还是朋友",
    "L03": "分手后收到礼物 寄来的礼物 情人节礼物 快递到了 把钱还我 分手礼物 快递 还东西 前任送的东西 退回 旧物还给她",
    "L04": "AA AA制 对半分 消费差异 消费观不同 共同账本 算账 计较钱 开销 财务 为钱吵架 吵架",
    "L05": "出不起首付 买不起房 相亲没下文 条件不合 房子问题 没再找我 现实原因 家境差 买房 房价差距 首付不够 消失了 不联系",
    "L06": "不办婚礼 办酒席 改口茶 不想办婚礼 婚礼流程 婚礼听谁的 婚礼吵架 家庭矛盾 结婚冲突",
    "L07": "远嫁父母 不同国家 担心太远 回家不方便 父母反对异地 跨国 父母不同意 父母反对 远距离",
    "L08": "老人恋爱 晚年爱情 鳏寡 分开住 不想同住 亡夫 老伴 老年恋爱 暮年 鳏夫 年迈 特别的家庭",
    "M01": "过去的婚姻 说出秘密 恋爱史 告诉你一件事 离过婚 婚史 告诉他过去 交往之前 不想说的秘密 不愿透露 婚前坦白",
    "M02": "再叫一遍 换个称呼 改称呼 改口叫 改名字 喊小名 换昵称 发糖 甜甜的 撒糖 小甜饼 有点甜 甜一点 甜蜜日常 情侣日常 叫名字 甜甜的日常",
    "M03": "谁付钱 抢着买单 谁来买单 总让他请 请吃饭 想请客 收入差距 经济不对等 不要你买单 总是你付钱 大男子主义",
    "M04": "被人搭讪 搭讪吃醋 约会迟疑 摆脸色 准备约会 穿搭 没有安全感 安全感 吃醋冷战 没安全感 醋意 周末约会 无端猜忌",
    "M05": "加班送饭 深夜送饭 送夜宵 送便当 打岔 职场恋爱 接错话 工作很累 加班时 关心她 怎么安慰 体贴她",
    "M06": "重复走位 再次求婚 回收告白 呼应上次 结局回收 重复选择 选项回收 选择回收 之前的选择 兑现选项 回收选择 玩家以前 玩家选过 分支回收 首尾呼应 伏笔回收",
    "M07": "惊喜落空 求婚仪式 不用那么麻烦 有点白费 白费功夫 求婚落差 对方没反应 感觉白忙 失望的惊喜",
    "M08": "说好不吼 堵门 吓到她 害怕你 瞪我 不敢说话 承诺落空 冷战后和好 吵架后和好 修复信任 道歉后 试探不安 发脾气",
    "M09": "联系父母 婆婆 未来婆婆 接长辈 伴侣家人 家里人 和家人相处 见家人 亲人关系",
    "M10": "终于回家 出院回家 筋疲力尽 松了口气 放松下来 病后 照顾她 照顾他 生病照顾 住院 担心你 平静的日常 累了 疲惫不堪",
    "N01": "第一次约会尴尬 相亲尴尬 少了一位号码 约会出糗 印象相反 相亲翻车 约会尴尬 初次约会 自己出糗",
    "N02": "聊得很好 聊得很开心 做朋友就好 聊得来没感觉 只想做朋友 网聊没感觉 聊得不错 没感觉 她只想做朋友 不想谈恋爱 不想再约 朋友结局",
    "N03": "她只是礼貌 她有意思吗 当成喜欢 是不是喜欢我 分别时 礼貌性的吻 当成约会 礼貌还是心动 好友线 误会好感 她是不是喜欢我 分不清友情和爱情 礼貌性 朋友还是恋人",
    "N04": "一起策划 一起搞砸 共同项目 一起创作 项目失败 没做成 相处轻松 轻松日常 一起胡闹 一起做傻事 两人合作 一起干活",
    "N05": "提前见面 两个人先见 单独出去 群体约会 想单独见 单独约会 朋友聚会之后 等不及想见你 两个人出去",
    "N06": "发错了 发错人 私聊 群聊 误发消息 发错群 怎么搭讪 怎么认识 聊天开头 怎么开始聊天 错发消息",
    "N07": "网恋 网上认识 网上聊天 网上谈恋爱 现实见面 从线上到线下 第一次奔现 线下见面 网友奔现 第一次线下 网友初见 邮件 聊了很久第一次见 见网友 线上到线下 网恋见面",
    "N08": "只接她电话 只接他电话 为她破例 只对你特殊 例外 接电话前 特别待遇 只对她特别 破例 电话里 电话",
    "N09": "发小重逢 竹马重逢 青梅重逢 童年好友 老同学重逢 再遇老同学 同学再见 老同学再会 久别同学 接你回家 旧友重逢 分别多年 学生时代 童年玩伴 长大后再见",
    "N10": "离异带娃 单亲恋爱 家长恋爱 带孩子再婚 两个家长 重组家庭 有孩子 再组家庭 父母爱情 单亲妈妈",
    "O01": "欢喜冤家 刚见面就吵 第一面就吵 初遇就吵 初遇拌嘴 竞争对手 不打不相识 争同一个 共同利益 第一次见面就吵 互看不顺眼",
    "O02": "斗嘴 拌嘴 斗嘴关心 拌嘴中关心 嘴硬心软 嘴上不饶人 相爱相杀 互怼中的关心 吵着吵着 开玩笑突然认真 嘴硬关心 玩笑突然认真",
    "O03": "约法三章 刚开始同住 合租规则 生活习惯不一样 家务分配 同居磨合 生活磨合 同居的第一天 搬到一起后 家庭习惯 对方家人",
    "O04": "旧梗回收 玩笑回收 前后呼应 之前的玩笑 反过来用 争房间 猜拳 反过来主动 旧梗重提 改口答应",
}


def normalize(s):
    return re.sub(r"[\s，,。:：、!?！？“”‘’「」《》\-·]+", "",
                  unicodedata.normalize("NFKC", s).casefold())


def normalize_words(words):
    return [normalize(s) for s in words.split()]


def work_names(card):
    """Use printed labels, never match words from the original plot or an invented example."""
    sources = re.findall(r"\[([^\]]+?) · [^\]]+\]\(", card["材料"])
    names = set()
    for source in sources:
        label = source.removesuffix(" 夫妇")
        names.add(normalize(label))
        names.update(map(normalize, SOURCE_ALIASES.get(source, ())))
    return names


def base_kind(material):
    if "夫妇" in material:
        return "口述"
    if any(work in material for work in ("CLANNAD", "Summer Pockets", "白色相簿")):
        return "游戏"
    if any(work in material for work in ("傲慢与偏见", "劝导", "活着", "挪威的森林")):
        return "小说"
    return "韩剧"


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
            keys = KEYS if group in DEEP else CORE
            if (not re.fullmatch(group + r"\d{2}", ident) or not name or len(parts) != len(keys)
                    or set(fields) != set(keys) or not all(s.strip() for s in fields.values())):
                raise ValueError(f"条目格式有误 {path.name} {ident}")
            if group in DEEP:
                stage, kind = fields["标签"].split()[0], DEEP[group][1]
                if stage not in TOPICS.values():
                    raise ValueError(f"无效阶段 {ident} {stage}")
            else:
                stage, kind = TOPICS[group], base_kind(fields["材料"])
            cards.append({
                "id": ident, "标题": name, "阶段": stage, "类型": kind,
                "层级": "精读" if group in DEEP else "基础", **fields,
            })
    if len(cards) != len({row["id"] for row in cards}):
        raise ValueError("条目编号重复")
    return cards


def eligible(card, stage=None, deep=False, kind=None):
    if stage and card["阶段"] != stage:
        return False
    if deep and card["层级"] != "精读":
        return False
    if kind == "亲历":
        return card["层级"] == "精读" and card["类型"] == "口述" and card["id"] not in INDIRECT
    return not kind or card["类型"] == kind


def match(query, card):
    def hits(phrases, weight):
        return max((weight * min(6, len(word)) for word in phrases if word and word in query), default=0)

    ident = card["id"]
    if query == ident.lower():
        return 1000
    tags = set(normalize_words(card["标签"]))
    if card["层级"] == "精读":
        # The first tag is a route stage, not independent evidence for this example.
        tags.discard(normalize(card["阶段"]))
    cues = set(normalize_words(CUES.get(ident, "")))
    title = normalize(card["标题"])
    score = max(hits(cues, 7), hits(tags, 5)) + hits(work_names(card), 32)
    if not score and normalize(card["阶段"]) == query:
        score = 1
    if title in query:
        score += 80
    if score:
        score += 3 * sum(t in query for t in tags)
        score += 2 * (normalize(card["阶段"]) in query)
        score += 3 * sum(t in query for t in cues - tags)
    return score


def search(cards, query, stage=None, limit=3, study=False, deep=False, kind=None, pair=False):
    """Rank the anchor first. A requested comparison may come from another work."""
    q = normalize(query)
    quoted = {normalize(t) for t in re.findall(r"《([^》]+)》", query)}
    # Resolve source names before filtering. A missing title must not silently turn
    # into a scene from another book just because a common keyword also matched.
    if not quoted and q in COLLECTIONS:
        requested = COLLECTIONS[q]
        if kind and kind != requested:
            if {kind, requested} != {"口述", "亲历"}:
                return []
            requested = "亲历"
        kind, q = requested, ""
    named = quoted or {name for c in cards for name in work_names(c) if name in q}
    candidates = {c["id"]: c for c in cards if eligible(c, stage, deep, kind)}
    ranks = []
    for card in candidates.values():
        if named and not named.intersection(work_names(card)):
            continue
        score = match(q, card) if q else int(bool(stage or kind or deep))
        if score:
            ranks.append((-score, card["层级"] != "精读", card["id"]))
    selected = [ident for _, _, ident in sorted(ranks)[:limit]]
    question = None
    if pair and selected:
        selected = selected[:1]
        other, prompt = PAIRS.get(selected[0], (None, None))
        if other in candidates and limit >= 2:
            selected.append(other)
            question = prompt
    result = []
    for ident in selected:
        row = {k: v for k, v in candidates[ident].items() if study or k not in ("材料", "辨析")}
        if question:
            row["对读"] = question
        result.append(row)
    return result


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="检索 Galgame 中文恋爱写作卡。离线运行。")
    parser.add_argument("query", nargs="*", help="简短情境、作品名或编号")
    parser.add_argument("--stage", choices=TOPICS.values(), help="限定关系阶段")
    parser.add_argument("--kind", choices=KINDS, help="指定材料类别。亲历排除课堂转记与一般报道")
    parser.add_argument("--deep", action="store_true", help="只用精读页，排除旧版基础卡")
    parser.add_argument("--pair", action="store_true", help="取首条及配对卡，可跨作品，仍遵守阶段和类别")
    parser.add_argument("-n", "--limit", type=int, default=3, help="最多返回几条，默认 3")
    parser.add_argument("--study", action="store_true", help="显示出处、情节和辨析，可能有剧透")
    parser.add_argument("--json", action="store_true", help="以 JSON 数组输出")
    parser.add_argument("--list", action="store_true", help="列出符合条件的全部标题")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("条数应为正整数")
    if args.pair and (args.list or args.limit < 2):
        parser.error("--pair 需用至少两条的上限，不能同时使用 --list")
    cards = load_cards()
    query = " ".join(args.query).strip()
    if args.list and not query:
        rows = [c for c in cards if eligible(c, args.stage, args.deep, args.kind)]
    elif query or args.stage or args.kind or args.deep:
        rows = search(cards, query, args.stage, len(cards) if args.list else args.limit,
                      args.study, args.deep, args.kind, args.pair)
    else:
        parser.error("请给出情境、筛选条件或 --list")
    if args.list:
        rows = [{k: c[k] for k in ("id", "标题", "阶段", "类型", "层级", "标签")} for c in rows]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    elif not rows:
        print("未匹配当前条件。请用 --list 查看收录范围。")
        if args.deep and args.kind == "韩剧":
            print("精读中的韩剧为《契约同居》前两集的教学对白转写。另有韩文连载，归入「韩文剧本」。")
    else:
        for row in rows:
            print("##", row["id"], row["标题"], "·", row["阶段"], "·", row["类型"], row["层级"])
            for key in KEYS:
                if key in row:
                    print(f"- {key}｜{row[key]}")
            print()
        if "对读" in rows[0]:
            print("对读｜" + rows[0]["对读"])
        elif args.pair:
            print("当前范围内没有配对卡，仅返回首条。")


if __name__ == "__main__":
    main()
