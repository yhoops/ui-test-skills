已有 By、WebDriverWait、单行名称断言，且操作后完成文本会变化时使用。其余沿用项目写法。

按[格式](count-params.md)从用例和需求填参。核对 ID、增量和完成条件。在技能目录运行[脚本](../scripts/count_change.py)，只插入输出函数。校验失败核对源文件，别猜。

    python scripts/count_change.py 源文件绝对路径 名称断言行号 '参数行' --timeout 项目秒数
