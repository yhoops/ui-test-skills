# Python UI 自动化测试技能

面向 Python UI 自动化测试脚本的精简技能集，目标环境为 Pi、Claude Code、Codex 和 DeepSeekHarness。

## 安装和更新

在本仓库根目录用 Python 3.9 或更高版本运行。把路径换成已有业务项目的根目录，按使用的客户端选择一条命令。

    python install.py --client claude --project "D:/work/my-app"
    python install.py --client codex --project "D:/work/my-app"
    python install.py --client pi --project "D:/work/my-app"
    python install.py --client deepseek-harness --project "D:/work/my-app"

Claude Code 使用项目下的 `.claude/skills/`。其他三个客户端共用 `.agents/skills/`，同一项目安装一次即可。安装后新开会话。更新时先在本仓库执行 `git pull --ff-only`，再重跑原安装命令。

安装范围、指定目录和调用示例见 [环境入口](ENVIRONMENTS.md)。

## 日常使用

常规脚本入口是 python-ui-tests。它先从用户可观察的业务结果推导最少测试动作，再按需读取浏览器、桌面或移动指南。项目没有清楚的框架时，先给出选型建议并等待用户确认。

低配模型优先沿用邻近用例。符合条件的 Selenium 计数测试可用[本地生成器](.agents/skills/python-ui-tests/references/count.md)复用已有名称断言，自动生成初值读取、点击、等待和数量断言。其他任务沿用项目写法。

显式运行 evolve-ui-tests 才会加载进化规则和目标项目经验。项目经验写入目标项目根目录的 .ui-test-skill/experience.md。共享核心修改只作为命令结果中的提议，用户确认后才更新。

在 Codex 新会话中用 `$evolve-ui-tests 提取 订单` 只读提取规则，再让 `$python-ui-tests` 按本次提取结果写用例。其他环境在对应命令后附同样的提取要求。

技能结构、质量和 token 对照方法见 [验收方法](validation/README.md)。
