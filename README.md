# Readme Twin

[简体中文](README.zh-CN.md)

Catch stale shell examples in translated READMEs. If the English install command moves to version 2 but the Chinese guide still says version 1, Readme Twin points to the line to review.

One Python file. No third-party dependencies, API key, or Markdown annotations. The checker reads examples without running them or editing your files.

## Try the sample

Use Python 3.10+ from the project root. On Windows, replace `python3` with `py -3` if needed.

```sh
python3 readme_twin.py examples/README.md examples/README.zh-CN.md
```

Expected output (exit 1 is intentional). The package names in the sample are fictional.

```text
examples/README.zh-CN.md:7 [translation-only] pip install demo-tool==1.0
1 line(s) to review in 1 translation(s).
```

Change 1.0 to 2.0 in the translated sample and run again to see a clean result. Restore the sample before running the unit tests.

## Use it in your project

Copy `readme_twin.py` into the repository. Pass the reference file first, followed by one or more translations. This command lists shell lines unique to each translation.

```sh
python3 readme_twin.py README.md README.zh-CN.md
```

For fewer false alarms, use Git history. After editing the original, run this **before committing** from inside the repository.

```sh
python3 readme_twin.py --base HEAD README.md README.zh-CN.md
```

A line is flagged only if it appeared in **both** files at the base revision, disappeared from the current reference, and remains in the current translation. Existing regional mirror commands stay out of the report. For a pull request, replace HEAD with the base commit SHA and make sure that commit and both paths are available locally. The working tree is always the current version.

Add `--json` for structured output. Exit codes are 0 for no findings, 1 for review, and 2 for invalid input or a Git error. Reports include literal example lines. Review logs before sharing them.

## Scope

- Matches top-level backtick and tilde fences labeled sh, shell, bash or zsh. Skips blank lines and full-line comments. Ignores surrounding whitespace, an initial dollar prompt, repeated lines and order.
- Compares text line by line. Output inside shell blocks, translated arguments and inline comments may produce extra findings. Multiline commands are split.
- Does not detect missing commands in the translation, check version validity, or judge translation quality. If the reference has no supported commands, the check stops with exit 2.
- Review differences manually. A regional mirror or a platform-specific example can be intentional.

## Contributing

```sh
python3 -m unittest -v
```

For a false positive or missed update, please include two small Markdown samples, your command, the expected result and the actual output. Remove secrets first.

[MIT license](LICENSE)
