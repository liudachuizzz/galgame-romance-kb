# 心动笔记 · Galgame 恋爱情感知识库

写感情戏时，先找一件这两个人一起经历过、其他人未必知道的小事。

> **玩家曾经选过「等结束了我再来」。**
>
> 一直到面试结束，手机都没响。
>
> 我站在电梯里，打了个空格。发送键是灰的。
>
> 我换成一颗句号。
>
> **阿禾**　几楼？

她为什么懂那颗句号？另一条路线里，玩家甚至没去过那间洗衣房。读[完整试写《发不出去的空格》](skills/galgame-romance/references/example.md)，看同一场戏怎么接三种前情。

## 直接读

48 张中文写作卡，每张包含可核对的材料、写法、原创试写、选项回收和容易写假的地方。**各主题页有剧透**。命令行默认省略材料栏。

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

> 帮我写一场 Galgame 的前任重逢。她仍会帮我，但连谢谢都不愿意听。两人今天不能复合。

> 用 $galgame-romance 改这段告白。保留女主的口头习惯，检查没收到信的玩家能否读懂。

在多个项目中使用同一技能时，把每个项目自己的口吻、禁忌和选项记录放回该项目。不要把私人剧情提交到公共库。

## 只查资料，不调用模型

在仓库根目录执行。若系统使用 python3 命令，可替换下方的 python。

```sh
python -X utf8 skills/galgame-romance/scripts/lookup.py "冷战后 道歉" -n 2
python -X utf8 skills/galgame-romance/scripts/lookup.py "劝导" --study
python -X utf8 skills/galgame-romance/scripts/lookup.py B06 --json
python -X utf8 skills/galgame-romance/scripts/lookup.py --list --stage 离别
```

检索按标题、标签、作品名和常用说法匹配。请给正向关键词，例如「分手后 习惯」，别把一整篇大纲当作问题。它不会判断否定句或理解每个生僻说法。没有合适的结果可以直接翻主题页。脚本无需密钥，不联网，不改写模型参数。使用 AI 写作时，所选材料会进入对应的模型上下文。

## 资料和验证

[阅读范围与来源](SOURCES.md)列出原文章节、出版社导读、分集简介、新闻报道、口述访谈及游戏介绍。原作情节只作简短转述，写作建议是一种解读。示例均为原创练习，未做真人盲测。

[场景工作表](skills/galgame-romance/references/scene.md)改编自 MIT 授权的 [romance-fanfic-canon](https://github.com/Furioso1234/romance-fanfic-canon)，保留[许可和署名](skills/galgame-romance/THIRD_PARTY_LICENSE.txt)。这份第三方许可仅指所用上游材料。

```sh
python -X utf8 -B -m unittest discover -s tests -v
```

测试检查卡片、检索排序、来源、内部链接和跨目录运行。它们能发现失效的内部链接和串卡，无法替你判断一句话是否动人。
