# DoCoDe

**Do**main-**Co**nditioned **De**coding：面向"自然语言 → PDDL problem 文件"翻译的领域条件化约束解码。

思路：从 domain 文件自动编译出解码语法，让 LLM 在生成 problem 文件时不可能写出与 domain 不符的内容（虚构谓词、参数个数错、未声明对象、类型错）。研究问题、实验设计和时间表见 [PLAN.md](PLAN.md)。

## 当前状态

已完成不依赖模型的核心部分，只用 Python 标准库（≥3.10），无需安装任何依赖：

| 模块 | 作用 |
|---|---|
| `docode/sexpr.py`、`docode/pddl.py` | 读取 PDDL domain / problem（类型层级、谓词签名、对象、初始状态、目标） |
| `docode/conformance.py` | 检查 problem 是否符合 domain，并把每个错误归类、标注"哪一级约束能防住它" |
| `docode/grammar/cfg.py` | 语法的内部表示；可导出 llama.cpp 的 GBNF 格式，也自带纯 Python 识别器用于测试 |
| `docode/grammar/problem_grammar.py` | 三个约束层级的语法：L1 通用、L2 domain 条件、L3 对象条件（两阶段） |
| `docode/serialize.py` | 把 problem 写成语法所接受的固定排版 |

尚未实现：模型推理后端、求解与等价性评测、基线方法、重规划循环。

## 用法

```bash
# 运行测试
python3 -m unittest discover -s tests -t .

# 打印某个 domain 的 L2 语法（GBNF）
python3 -m docode.cli grammar --level 2 --domain data/domains/blocksworld/domain.pddl

# 检查一个 problem 文件，并报告每个错误最低能被哪一级约束防住
python3 -m docode.cli check --domain data/domains/blocksworld/domain.pddl \
                            --problem data/domains/blocksworld/example_problem.pddl

# L3 两阶段：先打印第一阶段语法；拿到模型输出的 header 后，再打印第二阶段语法
python3 -m docode.cli grammar --level 3 --domain data/domains/logistics-lite/domain.pddl
python3 -m docode.cli grammar --level 3 --domain data/domains/logistics-lite/domain.pddl --header header.txt
```

## 在 GPU 机器上运行

需要一张支持 BF16 的 NVIDIA 显卡和较新的驱动；不需要 CUDA 编译器（vLLM 的安装包自带运行库；后端默认关闭需要现场编译的 FlashInfer 采样器，我们用贪心解码，不受影响）。

```bash
bash scripts/setup_gpu.sh        # 一次性：建 .venv、装 vLLM、下载两个小模型（约 9 GB），可重复运行
.venv/bin/python -m unittest discover -s tests -t .
.venv/bin/python scripts/gpu_smoke_test.py --model models/Qwen2.5-1.5B-Instruct
```

冒烟测试用 4 道手写的 BlocksWorld 题把 L0–L3 各跑一遍，报告：输出是否符合 domain（conform）、是否与标准答案一致（exact）、推理引擎的约束输出是否被本项目自己的识别器接受（in-grammar，用来验证导出的语法格式与引擎兼容）、以及推理速度。

### 正式实验（Planetarium 子集）

```bash
bash scripts/setup_eval.sh                                   # 一次性：评测环境 .venv-eval（Planetarium，纯 CPU）
.venv-eval/bin/python scripts/make_subset.py --per-cell 25   # 分层抽样，固定随机种子；写入 data/planetarium/
.venv/bin/python scripts/run_experiment.py --model models/Qwen2.5-1.5B-Instruct     # GPU：L0/L1/L2/L3/L3n
.venv-eval/bin/python scripts/evaluate_run.py experiments/runs/Qwen2.5-1.5B-Instruct # CPU：打分并汇总
```

生成和评测分成两步、两个环境：Planetarium 的依赖不会影响 vLLM，评测也不占 GPU。主指标是 Planetarium 的语义等价性；同时报告可解析率、domain 符合率、L0 失败样本的错误类型分布，以及约束解码的“重干预”（语法屏蔽掉模型 ≥50% 概率质量的步骤）统计。

`scripts/gateway_check.py` 用来探测一个 OpenAI 兼容的模型网关是否支持语法约束参数（只用标准库，不需要 GPU）。

## 支持的 PDDL 范围

problem 文件：有类型或无类型的 `:objects`；`:init` 中的正原子；由 `and` / `or` / `not` 组成的目标。
不支持：数值流、量词（`forall` / `exists`）、`imply`、`:metric`、`(either ...)` 类型的对象声明。遇到这些会明确报 `unsupported_construct`，不会静默出错。

语法不能防住的：重复声明同一个对象；以及一切语义错误（事实写错、漏写、目标写反）——这些需要与标准答案对比才能发现。
