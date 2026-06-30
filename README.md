# 材料学习助手

本项目是一个本地运行的电子电路材料学习与查询工具。第一版面向新人销售，支持内部编码查询、材料参数解释、库存进出信息、资料证据状态和学习路径。

## Development

```powershell
python -m unittest discover -s tests -v
python -m material_learning.app_server --host 127.0.0.1 --port 8787
```

Open `http://127.0.0.1:8787/`.

