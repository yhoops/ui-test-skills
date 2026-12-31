# Python UI 自动化测试技能

面向 Python UI 自动化测试脚本的精简技能集，目标环境为 Pi、Claude Code、Codex 和 DeepSeekHarness。

常规脚本入口是 python-ui-tests。它先从用户可观察的业务结果推导最少测试动作，再按需读取浏览器、桌面或移动指南。项目没有清楚的框架时，先给出选型建议并等待用户确认。

低配模型优先沿用邻近用例。符合条件的 Selenium 计数测试可用[本地生成器](.agents/skills/python-ui-tests/references/count.md)复用已有名称断言，自动生成初值读取、点击、等待和数量断言。其他任务沿用项目写法。

显式运行 evolve-ui-tests 才会加载进化规则和目标项目经验。项目经验写入目标项目根目录的 .ui-test-skill/experience.md。共享核心修改只作为命令结果中的提议，用户确认后才更新。

在 Codex 新会话中用 `$evolve-ui-tests 提取 订单` 只读提取规则，再让 `$python-ui-tests` 按本次提取结果写用例。其他环境在对应命令后附同样的提取要求。

各环境的发现位置和命令语法见 [ENVIRONMENTS.md](ENVIRONMENTS.md)。技能结构、质量和 token 对照方法见 [validation/README.md](validation/README.md)。
