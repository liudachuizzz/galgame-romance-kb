# 写作知识库 · 情感写作

给中文小说、网文、剧本和互动故事的作者。可以拿着一段读不顺的文字来改，也可以拿着一个还没想明白的决定来找写法。

**[情感写作总入口](skills/emotion-writing/SKILL.md)** 按写作问题、人物关系和感受分别取用资料。**[爱情专题](skills/galgame-romance/SKILL.md)** 提供具体的作品与访谈笔记。写亲情时也能用开场和对白的方法。写游戏时，故事可以只讲友情。

## 从一段开场试起

> 每周五放学，我都去校广播站，跟姚青一起播失物招领。
>
> 说是一起，其实她得念两页稿子，我只在最后说一句「下周五见」。

如果把这句话录好，以后放录音就行了。那我每周五还来干什么？

读[《下周五见》剧本与复盘](skills/galgame-romance/references/friday.md)，或在 GitHub 打开 [friday.html](examples/friday.html)，点文件页的 Download raw file。下载后用浏览器打开，离线可玩。两次选择，四个结尾。

## 先找稿子最需要的东西

| 你读到这里的感觉 | 可试的办法 |
| --- | --- |
| 前两句在干什么，为什么突然开玩笑 | [开场](skills/emotion-writing/references/craft/opening.md) |
| 旁白零碎、视角混乱、人物动作像套出来的 | [叙述](skills/emotion-writing/references/craft/narration.md) |
| 所有人说话一个样，互相抛金句 | [对白](skills/emotion-writing/references/craft/dialogue.md) |
| 认识了十章，还是不知道为什么信得过对方 | [情绪推进](skills/emotion-writing/references/craft/arc.md) |
| 该动人的地方太快，解释了半天又太满 | [节奏](skills/emotion-writing/references/craft/pace.md) |
| 我只答应了今天，游戏替我决定了一辈子 | [互动选择](skills/emotion-writing/references/craft/branch.md) |
| 我读明白了，但没有兴趣点下一页 | [试读](skills/emotion-writing/references/craft/read.md) |

再按本场人物最在乎的关系找一页。各页的短例均为原创。

| 情感线 | 这场戏能从哪里写起 |
| --- | --- |
| [爱情](skills/emotion-writing/references/lines/romance.md) | 见面的由头消失了，谁还会再来 |
| [友情](skills/emotion-writing/references/lines/friendship.md) | 本以为会第一个知道的事，居然在群里才听说 |
| [亲情](skills/emotion-writing/references/lines/family.md) | 母亲伸手帮忙的时候，女儿第一次想自己做 |
| [个人成长](skills/emotion-writing/references/lines/growth.md) | 落选后回过头，才发现自己一直在主动照看这支队伍 |

爱情线另有下方的作品案例库。其余三条线提供写作方法与示范，尚未收录对应的原作精读专题。

## 按人物的感受找写法

朋友被录取那天，我有两种心情。

> 小满打来电话，说她考上了。我在寝室走廊上蹦了一下，拖鞋飞下楼去了。
>
> 她笑够了，问我邮箱刷出来没有。
>
> 「我妈来电话了，待会儿跟你说。」
>
> 我蹲在楼梯上捡拖鞋，想起复试那天，小满一出考场就跟我说，最后一题她没答上来。
>
> 那题我答上来了。

这些短例可以跨关系使用。想写[委屈](skills/emotion-writing/references/feelings/hurt.md)、[嫉妒](skills/emotion-writing/references/feelings/envy.md)、[难堪](skills/emotion-writing/references/feelings/embarrassment.md)、[内疚](skills/emotion-writing/references/feelings/guilt.md)、[想念](skills/emotion-writing/references/feelings/missing.md)、[不安](skills/emotion-writing/references/feelings/worry.md)、[安心](skills/emotion-writing/references/feelings/relief.md)、[高兴](skills/emotion-writing/references/feelings/joy.md)、[失落](skills/emotion-writing/references/feelings/loss.md)、[心疼](skills/emotion-writing/references/feelings/care.md)，都可以先看人物为什么偏偏记住一件小事，再决定这份心情需要说出口多少。

## 在 Codex 里使用

如果已经安装这套个人技能，新开会话就能使用。可以像平时一样写需求。Codex 可以根据请求选用相应技能，想指定入口也可以点名。

> 用 $emotion-writing 改这段开头。保留人物说话的习惯，先帮我找到读者从哪一句开始跟不上。

> 用 $emotion-writing 写一对好朋友搬离合租房的最后一晚。只写友情，其中一人早就盼着能有间自己的屋子。

> 用 $galgame-romance 写毕业告白。玩家上周可以选择有没有告诉她，自己要去外地上学。

首次安装可下载[仓库压缩包](https://github.com/liudachuizzz/galgame-romance-kb/archive/refs/heads/main.zip)并解压，或使用 Git。

```sh
git clone https://github.com/liudachuizzz/galgame-romance-kb.git
cd galgame-romance-kb
python -X utf8 install.py
```

用压缩包时，在包含 install.py 的目录只执行最后一行。脚本使用 Python 3.9+ 标准库。两个技能并列安装在 `$CODEX_HOME/skills`，未设置 CODEX_HOME 时使用个人目录下的 `.codex/skills`。已有同名目录时默认不覆盖。没有 Python 时，可以把 `skills/` 下的两个文件夹复制到个人技能目录中，保留其他技能。若已有同名文件夹，先另行备份。之后按各页链接阅读。

**从已有版本升级**　取得新版仓库后运行 `python -X utf8 install.py --update`。旧的同名目录会完整保存在 `$CODEX_HOME/skill-backups/` 下，终端会打印实际位置。升级采用仓库里的新文件，个人改动需要从备份核对后自行合并。其他技能不受影响。

## 离线查阅与扩充

在仓库根目录运行，或从任何项目给出脚本绝对路径。

```sh
python -X utf8 skills/emotion-writing/scripts/guide.py --list
python -X utf8 skills/emotion-writing/scripts/guide.py "开头看不懂" --line 通用
python -X utf8 skills/emotion-writing/scripts/guide.py --line 友情 --craft 对白 --feeling 高兴 --feeling 嫉妒
python -X utf8 skills/emotion-writing/scripts/guide.py --line 爱情 --craft 情绪推进 --case "毕业告白" --pair
```

总入口按关键词推荐至多一篇技法、一条情感线和两种感受。多条线都命中时，先不选关系。短句检索有局限，使用 `--line`、`--craft`、`--feeling` 可以直接指定。`--feeling` 可以重复。爱情案例需要 `--case`，只返回精读卡的写法、后果和失效条件，不自动带入示范台词。需要查来源或读完整卡片时用下文的爱情查询。

给不同项目保留口味时，在项目里单独保存作者笔记。新增一篇写作技巧只需添加对应的 Markdown，检索脚本会自动发现。需要独立工具和大量资料的方向可以在 `skills/` 下并列扩展。见[怎样扩充写作知识库](skills/emotion-writing/references/extend.md)。

## 爱情专题 · 按材料找场景

这里有 **120 张中文写作卡**。默认先查 72 张精读卡。每张卡把出处、情节、编剧判断、原创对白、选项后果和容易失效的条件分开。主题页和原文链接含剧透。

| 需要解决的问题 | 直接阅读 |
| --- | --- |
| 双方眼里不同的细节、插话、改观、误判 | [小说场景 G](skills/galgame-romance/references/austen.md) |
| 长篇伏笔、分手理由、过去的决定和今日的代价 | [长篇前后对照 H](skills/galgame-romance/references/longform.md) |
| 同桌、双向暗恋、社团、毕业和多年后才懂的事 | [中文校园 I](skills/galgame-romance/references/campus.md) |
| 雨天、共处、无话可说、木讷与误听 | [日文校园 J](skills/galgame-romance/references/rain.md) |
| 情书、异地、约而未见、真实经历中的留白 | [中文亲历与转记 K](skills/galgame-romance/references/recollections.md) |
| 分手后合租、收入、做家务、父母和晚年相伴 | [现实难题 L](skills/galgame-romance/references/household.md) |
| 韩文原创恋爱剧本的改口、走位、争执与重演 | [韩文连载剧本 M](skills/galgame-romance/references/korean.md) |
| 韩国短网剧里初遇就拌嘴、约法三章、旧梗回收 | [韩剧分集对白 O](skills/galgame-romance/references/webdrama.md) |
| 同一场约会的不同答案、网友见面、朋友重逢 | [双人访谈 N](skills/galgame-romance/references/interviews.md) |

[精读清单](skills/galgame-romance/references/sources-deep.md)标明读到了哪一章、哪一篇。韩文材料包括作者公开的连载剧本第 1 至 76 篇，以及短网剧《契约同居》前两集的教学对白转写。26 张现实经历卡里有 22 张取自当事人自述或访谈，另外 4 张取自课堂转记或报道。一篇访问可以有多位当事人。

### 基础卡

另有 48 张基础卡，涵盖小说、韩剧、恋爱游戏和现实访谈。部分依据导读、剧情简介或报道，见[基础材料清单](SOURCES.md)。可按需单独参考。

| 想写什么 | 从这里开始 |
| --- | --- |
| 从搭档到心动，为什么会想再见 | [A · 初遇与吸引](skills/galgame-romance/references/meeting.md) |
| 吃醋、绕路、以玩笑收回的告白 | [B · 暗恋与试探](skills/galgame-romance/references/signals.md) |
| 忙碌、拌嘴、一起做无用的事 | [C · 热恋与日常](skills/galgame-romance/references/intimacy.md) |
| 吵架、尊严、失约、彼此都有道理 | [D · 争吵与裂痕](skills/galgame-romance/references/conflict.md) |
| 想念、毕业、分手后的肌肉记忆 | [E · 离别与余韵](skills/galgame-romance/references/parting.md) |
| 旧情、道歉、明确拒绝、回收玩家选择 | [F · 重逢、和解与结局](skills/galgame-romance/references/repair.md) |

想看前一次选择如何改变下一场戏，可以先读[《发不出去的空格》](skills/galgame-romance/references/example.md)，再用[分支工作表](skills/galgame-romance/references/scene.md)。想积累自己的口味，参考[作者笔记](skills/galgame-romance/references/personal.md)。

### 单独查阅爱情卡片

在仓库根目录执行。若系统使用 python3 命令，可替换下方的 python。

```sh
python -X utf8 skills/galgame-romance/scripts/lookup.py "毕业告白" --deep --pair
python -X utf8 skills/galgame-romance/scripts/lookup.py "合租" --deep --kind 亲历 -n 2
python -X utf8 skills/galgame-romance/scripts/lookup.py "《青春的戀》" --deep --study
python -X utf8 skills/galgame-romance/scripts/lookup.py --deep --list --kind 韩文剧本
python -X utf8 skills/galgame-romance/scripts/lookup.py "欢喜冤家" --deep --kind 韩剧 --study
python -X utf8 skills/galgame-romance/scripts/lookup.py B06 --json
```

- 命令行保留全库检索。加 `--deep` 才会像技能默认用法一样排除全部基础卡。指定作品时，给书名加《》。
- `--pair` 在最贴近的精读卡后附上另一张卡和对照问题，可能跨作品。只想读某部作品就不用配对。限定材料或阶段后可能只剩一张卡。
- 默认省略原作材料和辨析。用 `--study` 看详情，用 `--stage 离别` 等参数限定情感阶段。用 `--kind 亲历` 仅查精读中的当事人自述或访谈，`--kind 口述` 还包括转记和报道。

检索按标题、标签、作品名和常用说法匹配。请给正向关键词，例如「分手后 习惯」。它不会判断否定句或理解每个生僻说法。没有合适的结果可以直接翻主题页。离线检索无需密钥，不联网。使用 AI 写作时，所选材料会进入对应的模型上下文。

## 资料和验证

[阅读范围与来源](SOURCES.md)列出两批材料的区别。原作情节只作简短转述，写作建议是一种解读。示例均为原创练习，未做真人盲测。

[场景工作表](skills/galgame-romance/references/scene.md)改编自 MIT 授权的 [romance-fanfic-canon](https://github.com/Furioso1234/romance-fanfic-canon)，保留[许可和署名](skills/galgame-romance/THIRD_PARTY_LICENSE.txt)。这份第三方许可仅指所用上游材料。

```sh
python -X utf8 -B -m unittest discover -s tests -v
```

测试检查主题选择、扩展发现、安装与更新、卡片来源、检索排序、内部链接、短戏分支和跨目录运行。它们能发现失效的内部链接和串卡，无法替你判断一句话是否动人。
