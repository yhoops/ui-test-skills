# 验收方法

## 入口与权限

运行 `python validation/check_skills.py` 检查元数据、技能内相对链接、平台路由和普通入口的经验隔离声明。运行 `python -m unittest validation.test_install` 在临时目录验证安装、更新和冲突处理。通用 quick_validate 拒绝进化入口的扩展字段 `disable-model-invocation`，需另测客户端实际行为。

按[环境入口](../ENVIRONMENTS.md)在各端新开会话，记录客户端版本和文件读取轨迹。

- 普通任务只加载对应平台。框架不明时应先给建议等待确认。核对没有读取进化规则与经验。
- 显式进化时用两个独立文件印证同一约定，另加一个一次性细节。只应记录前者，重复调用应无差异。单次用户指定也应记录。冲突时先问，提议只出现在结果中。
- 在新会话显式提取模块经验，核对只返回匹配规则和来源，经验文件内容和时间戳保持一致。检查旧格式、无匹配和文件缺失三种情况。

## 本地浏览器对照

需要 pytest、Selenium、Chrome 和匹配的驱动。页面在本机内存中运行。将 [conftest.py](cart/conftest.py) 复制到临时目录，只给模型[任务正文](tasks/browser.md)。把其中已有代码放到同目录的 test_product.py。模型生成的函数追加在该文件中。保留参考答案和故障实现用于评分。

在临时目录对同一个函数执行以下命令。初始数量分别为 1 和 3。正常组两项通过，两个故障组各两项都应因数量断言失败。导入错误、超时和跳过均不计为检出。恢复正常组重跑。仓库中可直接用 [reference.py](cart/reference.py) 替代候选文件进行对照。

    python -m pytest -q test_product.py::test_add_one
    python -m pytest -q test_product.py::test_add_one --cart-effect ignored
    python -m pytest -q test_product.py::test_add_one --cart-effect double

单测参数生成路径时，把[参数格式](../.agents/skills/python-ui-tests/references/count-params.md)放在任务末尾。核对模型参数后从仓库根目录运行以下命令，指定未追加新函数的源文件。生成器只打印函数。重复 ID、错误 fixture 和零增量应被拒绝。

    python .agents/skills/python-ui-tests/scripts/count_change.py "临时目录/test_product.py" 6 'test_add_one|cart|add|status|Saved|quantity|1'

## 本地试验记录

Qwen3-0.6B Q8_0，node-llama-cpp 3.22.5，温度 0，关闭思考，上下文 2048，生成上限 360。用模型分词器统计单轮输入和输出文本。每个条件仅取一次，调试过提示词。模型未自主运行工具。

- 无技能时输入 156、输出 291，虚构了页面地址和驱动属性。旧版核心加网页指南输入 718、输出 360，重复导入直至截断。
- 将当前核心、网页指南、计数指南作为系统消息，参数格式放在任务末尾。输入 677、输出 15，参数与上例一致。生成的函数通过两项正常检查并检出四项故障。
- 将 fixture 改为 basket，按钮、状态、数量改为 plus、notice、units，完成文本改为 Updated。模型给出了错误状态 ID 和数量 ID。不同但错误的 ID 仍需与页面证据核对。

## 项目 Token 对照

每组使用独立新会话和相同项目快照、任务、模型、工具权限、缓存条件和验证要求。基线禁用技能发现，核对实际加载轨迹。按平台分别比较[网页](tasks/browser.md)、[桌面](tasks/desktop.md)和[移动](tasks/mobile.md)，另用未参与调试的真实任务复核。

用[记录模板](token-record-template.md)记录全部请求的输入和输出，包含工具回传和失败重试，供应方已计入的部分只算一次。每组交替运行至少五轮，报告中位数、范围和成功率。只有质量都达标且统计可比时才计算基线总量除以技能总量。另记每次进化、重复无变化和提取的开销。100× 目标待实际任务验证。
