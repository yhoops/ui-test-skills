# 环境入口

[安装脚本](install.py) 从本仓库的 `.agents/skills/` 复制两项完整技能。每份安装都带有自身的指南、脚本和调用策略。Claude Code 直接读取生成的技能，业务项目可以独立于源码仓库运行。

| 客户端参数 | 项目内目录 | 编写测试 | 显式进化 |
| --- | --- | --- | --- |
| claude | .claude/skills/ | /python-ui-tests | /evolve-ui-tests |
| codex | .agents/skills/ | $python-ui-tests | $evolve-ui-tests |
| pi | .agents/skills/ | /skill:python-ui-tests | /skill:evolve-ui-tests |
| deepseek-harness | .agents/skills/ | /python-ui-tests | /evolve-ui-tests |

Pi 需启用技能命令。DeepSeekHarness 的斜杠命令和显式调用策略需在实际客户端版本上确认。项目级安装示例见 [README](README.md)。

## 指定安装范围

如需安装到用户级或自定义目录，用 `--skills-dir` 直接指定客户端扫描的 skills 文件夹。以 Claude Code 为例：

    python install.py --skills-dir "~/.claude/skills"

安装器只管理 `python-ui-tests` 和 `evolve-ui-tests`。业务经验由显式进化命令在业务项目下维护。若要在本仓库内使用 Claude Code，可运行 `python install.py --client claude --project .`。

## 升级与冲突

更新源码后重跑同一命令。原版 Claude 跳转文件会自动升级。每个技能下的 `.ui-test-skills.sha256` 用于判断本地修改。遇到冲突时，把提示中的技能目录移到扫描范围外，核对并保留本地改动，再重新安装。共享规则只在源码仓库维护。

若提示安装中断，先确认没有其他安装进程。检查目标 skills 目录下的 `.ui-test-skills-install/old/`，备份并恢复中断前的技能，再移出暂存目录并重试。
