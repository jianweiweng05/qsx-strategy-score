# Contributing / 贡献指南

Bug reports, reproducible examples and small, focused pull requests are welcome.

1. Check [existing issues](https://github.com/jianweiweng05/qsx-strategy-score/issues) first. For bugs, include the QSX and Python versions, the command you ran, what you expected, and what happened. If data is needed, share a small synthetic or redacted CSV, not your private strategy files, account data, or API keys.
2. Fork the repository, make changes on a branch, and open a pull request. Explain the change and how you verified it. For scoring or input changes, add a regression test.
3. From the repository root in a clean Python environment, install the development dependencies and run the tests:

   ```sh
   python -m pip install -e ".[dev]"
   python -m pytest
   ```

Report suspected security vulnerabilities privately using the [security policy](SECURITY.md), not a public issue.

欢迎提交问题、可复现示例和范围明确的 PR。

1. 先查阅[已有 Issues](https://github.com/jianweiweng05/qsx-strategy-score/issues)。报错时请提供 QSX 和 Python 版本、运行命令、预期结果及实际结果。如需样例，请使用小型合成或脱敏 CSV，不要上传私有策略、账户数据或 API 密钥。
2. Fork 后在新分支修改并提交 PR，说明改了什么、如何验证。若改动评分或数据输入逻辑，请加回归测试。
3. 在仓库根目录的独立 Python 环境中运行上面的安装和测试命令。

发现潜在安全漏洞请按[安全政策](SECURITY.md)私下报告，不要公开提 Issue。
