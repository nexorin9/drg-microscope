# DRG分组"放大镜"

分组依据解释工具。输入病历信息，输出本病例DRG分组依据说明。

## 功能特性

- 支持 CHS-DRG 分组规则解析
- 输出分组依据说明：相邻组对比、主要诊断/手术影响分析
- Web 界面 + CLI 两种使用方式
- 支持批量 CSV 导入

## 安装

pip install -r requirements.txt

## 快速开始

### CLI 模式

python -m src.cli.main --diagnosis 主要诊断 --secondary 次要诊断1,次要诊断2 --operation 手术操作1

### Web 模式

python -m src.web.app
# 访问 http://localhost:5000

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
