# 环境入口

规范技能文件位于 .agents/skills/。规则只在规范文件维护。环境入口只保存发现元数据，并指向规范技能。

| 环境 | 发现路径 | 显式进化命令 |
| --- | --- | --- |
| Pi | .agents/skills/ | 启用技能命令后使用 /skill:evolve-ui-tests |
| Claude Code | .claude/skills/ 入口指向 .agents/skills/ | /evolve-ui-tests |
| Codex | .agents/skills/ | $evolve-ui-tests |
| DeepSeekHarness | .agents/skills/ | 支持文档所述斜杠技能命令的客户端使用 /evolve-ui-tests |

进化技能在通用元数据中声明仅由用户调用，Codex 入口也关闭隐式调用。公司电脑上的 DeepSeekHarness 客户端和版本需先核实，再确认命令拼写。此仓库不决定用户级或项目级安装范围。

当前 Windows 环境创建符号链接需要管理员权限，因此 Claude Code 使用很薄的项目入口，直接指向规范技能文件，不复制规则。
