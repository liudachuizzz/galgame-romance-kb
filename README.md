# 心动笔记 · Galgame 恋爱情感知识库

两个人每周五都说「下周五见」。今天是他们最后一次搭档，这次说完，要不要问一句几点？

先玩一遍原创短戏 **《下周五见》**。在 GitHub 打开 [friday.html](examples/friday.html)，点文件页的 Download raw file，下载后用浏览器打开，离线可玩。两次选择，四个结尾。也可以直接读[剧本与复盘](skills/galgame-romance/references/friday.md)，或看另一场[只有一条路线看得懂的暗号](skills/galgame-romance/references/example.md)。

## 按场景找写法

这里有 **120 张中文写作卡**。技能默认查 72 张精读卡。每张卡把出处、情节、编剧判断、原创对白、选项后果和容易失效的条件分开。主题页和原文链接含剧透。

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

完整路线可配合[分支工作表](skills/galgame-romance/references/scene.md)。想积累自己的口味，参考[作者笔记](skills/galgame-romance/references/personal.md)。

## 在 Codex 里使用

已安装个人技能的机器不必重复安装。先任选一种方式进入仓库目录。

- 下载[仓库压缩包](https://github.com/liudachuizzz/galgame-romance-kb/archive/refs/heads/main.zip)并解压。在有 install.py 的文件夹里打开终端，通常是 galgame-romance-kb-main。
- 使用 Git 时，执行下面两行。

```sh
git clone https://github.com/liudachuizzz/galgame-romance-kb.git
cd galgame-romance-kb
```

进入目录后安装个人技能。

```sh
python -X utf8 install.py
```

脚本用 Python 3.9+ 标准库，将 [galgame-romance](skills/galgame-romance/SKILL.md) 复制到 `$CODEX_HOME/skills/galgame-romance`。未设置 CODEX_HOME 时使用个人目录下的 `.codex/skills/galgame-romance`。已有同名目录会停止，避免覆盖本地改动。更新前先将旧目录移出 skills 并妥善保留，再重新安装。没有 Python 也可以手动复制整个 `skills/galgame-romance` 文件夹，助手可按主题表阅读。

新开会话，像平时一样写需求。技能允许自动匹配，由宿主根据请求选择。如果没有命中，可以直接点名。

> 帮我写 Galgame 里的一段校园暗恋。她想和我多待十分钟，偏偏刚帮我把值日做完了。上周玩家可以选择有没有留她一起吃饭。

> 用 $galgame-romance 改这段告白。保留女主的口头习惯，检查没收到信的玩家能否读懂。

在多个项目中使用同一技能时，把每个项目自己的口吻、禁忌和选项记录放回该项目。不要把私人剧情提交到公共库。

## 只查资料，不调用模型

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

检索按标题、标签、作品名和常用说法匹配。请给正向关键词，例如「分手后 习惯」。它不会判断否定句或理解每个生僻说法。没有合适的结果可以直接翻主题页。脚本无需密钥，不联网，不改写模型参数。使用 AI 写作时，所选材料会进入对应的模型上下文。

## 资料和验证

[阅读范围与来源](SOURCES.md)列出两批材料的区别。原作情节只作简短转述，写作建议是一种解读。示例均为原创练习，未做真人盲测。

[场景工作表](skills/galgame-romance/references/scene.md)改编自 MIT 授权的 [romance-fanfic-canon](https://github.com/Furioso1234/romance-fanfic-canon)，保留[许可和署名](skills/galgame-romance/THIRD_PARTY_LICENSE.txt)。这份第三方许可仅指所用上游材料。

```sh
python -X utf8 -B -m unittest discover -s tests -v
```

测试检查卡片、检索排序、来源、内部链接、短戏分支和跨目录运行。它们能发现失效的内部链接和串卡，无法替你判断一句话是否动人。
