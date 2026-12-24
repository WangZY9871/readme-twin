# Readme Twin

[English](README.md)

英文文档的安装命令升级到 2.0，中文版却还让读者安装 1.0？Readme Twin 能指出需要复查的文件和行号。

只需一个 Python 文件。无需第三方依赖、API 密钥或文档标记。工具只读取示例，不会执行其中的命令或改写文档。

## 体验示例

在项目根目录使用 Python 3.10 或更高版本。Windows 下可将 `python3` 换成 `py -3`。

```sh
python3 readme_twin.py examples/README.md examples/README.zh-CN.md
```

示例故意保留一处差异，预期退出码为 1。示例包名为虚构名称，无需安装。

```text
examples/README.zh-CN.md:7 [translation-only] pip install demo-tool==1.0
1 line(s) to review in 1 translation(s).
```

把中文示例中的 1.0 改为 2.0，再运行一次，差异就会消失。运行单元测试前请还原示例。

## 在自己的项目中使用

复制 `readme_twin.py` 到仓库。第一个文件是原文，后面可以跟一份或多份译文。下面的命令会列出仅在译文里出现的 Shell 命令行。

```sh
python3 readme_twin.py README.md README.zh-CN.md
```

为了减少误报，可以使用 Git 历史。修改原文后，在**提交之前**进入仓库运行下面的命令。

```sh
python3 readme_twin.py --base HEAD README.md README.zh-CN.md
```

只有在旧版本中两份文档都包含某行、当前原文删改了它、译文还保留原样时，工具才会提醒。原本只有中文版使用的镜像命令不会触发提醒。检查 PR 时可将 HEAD 换成基准提交的 SHA，确保本地有该提交，且当时两份文件的路径都存在。工具始终以当前工作区文件作为新版。

加上 `--json` 可以输出结构化结果。退出码 0 表示没有发现差异，1 表示需要复查，2 表示输入或 Git 错误。报告会包含示例原文，分享日志前请检查内容。

## 检查范围

- 识别用反引号或波浪线围起、标注 sh、shell、bash 或 zsh 的顶层代码块。跳过空行和整行注释，忽略首尾空白、行首美元提示符、重复行和排列顺序。
- 按行比较文本。混入的终端输出、翻译过的参数和行尾注释都可能产生误报，多行命令会拆开处理。
- 暂时无法发现译文缺少的命令，也不判断版本号是否正确或翻译质量如何。原文没有可识别的命令时，工具以退出码 2 停止。
- 请人工复查差异，地区镜像或不同操作系统的示例可能本来就应该不同。

## 参与贡献

```sh
python3 -m unittest -v
```

反馈误报或漏报时，请提供两段最小 Markdown 示例、运行命令、预期结果和实际输出。请先删掉密钥等敏感信息。

[MIT 许可证](LICENSE)
