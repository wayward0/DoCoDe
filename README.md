# DoCoDe

**Do**main-**Co**nditioned **De**coding：面向"自然语言 → PDDL problem 文件"翻译的领域条件化约束解码。

思路：从 domain 文件自动编译出解码语法，让 LLM 在生成 problem 文件时不可能写出与 domain 不符的内容（虚构谓词、参数个数错、未声明对象、类型错）。研究问题和实验设计见 [PLAN.md](PLAN.md)。

## 主要模块

核心部分不依赖模型，只用 Python 标准库（≥3.10），无需安装任何依赖：

| 模块 | 作用 |
|---|---|
| `docode/sexpr.py`、`docode/pddl.py` | 读取 PDDL domain / problem（类型层级、谓词签名、对象、初始状态、目标） |
| `docode/conformance.py` | 检查 problem 是否符合 domain，并把每个错误归类、标注"哪一级约束能防住它" |
| `docode/grammar/cfg.py` | 语法的内部表示；可导出 llama.cpp 的 GBNF 格式，也自带纯 Python 识别器用于测试 |
| `docode/grammar/problem_grammar.py` | 三个约束层级的语法：L1 通用、L2 domain 条件、L3 对象条件（两阶段） |
| `docode/serialize.py` | 把 problem 写成语法所接受的固定排版 |

此外还有推理后端（vLLM / 网关）、Planetarium 评测、反馈修复与门控推理、重规划循环，以及端到端 Agent（见下文“端到端 Agent”）。实验结果见[论文](paper/main.pdf)，每次运行的原始输出和得分在 `experiments/`。

## 用法

```bash
# 运行测试（需要先按“实验步骤”第 1、2 步生成 data/planetarium/）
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

## 在 GPU 机器上做冒烟测试

需要一张支持 BF16 的 NVIDIA 显卡和较新的驱动；不需要 CUDA 编译器（vLLM 的安装包自带运行库；后端默认关闭需要现场编译的 FlashInfer 采样器，我们用贪心解码，不受影响）。

```bash
bash scripts/setup_gpu.sh        # 一次性：建 .venv、装 vLLM、下载两个小模型（约 9 GB），可重复运行
.venv/bin/python -m unittest discover -s tests -t .
.venv/bin/python scripts/gpu_smoke_test.py --model models/Qwen2.5-1.5B-Instruct
```

冒烟测试用 4 道手写的 BlocksWorld 题把 L0–L3 各跑一遍，报告：输出是否符合 domain（conform）、是否与标准答案一致（exact）、推理引擎的约束输出是否被本项目自己的识别器接受（in-grammar，用来验证导出的语法格式与引擎兼容）、以及推理速度。

## 实验步骤

下面按顺序列出论文实验的全部步骤。命令都在项目根目录执行。仓库里已存有我们全部的模型输出和得分（`experiments/`），所以有两种用法：

- **只核对论文里的数字**：做第 1、2 步，然后直接跳到第 8 步。不需要 GPU，也不需要密钥。
- **重新跑实验**：从第 1 步做到第 7 步。

### 第 1 步：安装评测环境（CPU）

```bash
bash scripts/setup_eval.sh        # 建 .venv-eval：Planetarium（用仓库里的 vendor/）和数据集工具
```

### 第 2 步：抽取测试题

```bash
.venv-eval/bin/python scripts/make_subset.py --per-cell 25                               # blocksworld 50 题 + gripper 50 题
.venv-eval/bin/python scripts/make_subset.py --domains floor-tile --name floor-tile      # floor-tile 100 题
```

题目来自 Hugging Face 上的 `BatsResearch/planetarium`，写入 `data/planetarium/`（不在 git 里）。随机种子固定，重新抽取得到的题目与我们用的逐字节相同。两条命令要按这个顺序执行。下载慢时先设置 `export HF_ENDPOINT=https://hf-mirror.com`。

floor-tile 中有 50 题的描述本身有缺陷（把机器人的名字印在了格子的位置上），分析推理、门控和执行时只用其余 50 题，判断方法见 `docode/data.py` 的 `garbled`。

### 第 3 步：安装求解器 Fast Downward

```bash
bash scripts/setup_planner.sh     # 下载并编译到 tools/downward/，需要 git、cmake、make 和 C++ 编译器
```

要放在第 2 步之后，因为脚本最后的自检会用到那里的 domain 文件。没有 `cmake` 时可以装在评测环境里：

```bash
uv pip install --python .venv-eval/bin/python cmake
PATH="$PWD/.venv-eval/bin:$PATH" bash scripts/setup_planner.sh
```

装好后运行测试，应当全部通过：

```bash
.venv-eval/bin/python -m unittest discover -s tests -t .
```

### 第 4 步：准备模型

实验脚本通过 OpenAI 兼容接口调用模型，接口必须支持 `structured_outputs` 的语法约束。在自己的 GPU 上用 vLLM 启动（以 Qwen3-4B 为例）：

```bash
MODELS="Qwen3-4B" bash scripts/setup_gpu.sh       # 建 .venv、装 vLLM、下载模型到 models/
VLLM_USE_FLASHINFER_SAMPLER=0 .venv/bin/vllm serve models/Qwen3-4B --served-model-name Qwen3-4B \
    --reasoning-parser qwen3 --max-model-len 16384 --gpu-memory-utilization 0.85 --port 8000
```

`--reasoning-parser qwen3` 只用于 Qwen3，Qwen2.5 和 GLM-4 要去掉。`setup_gpu.sh` 只会下载 Qwen 的模型，GLM-4-9B-0414 需自行下载。

然后在另一个终端把地址和密钥放进环境变量，并检查接口是否真的执行语法约束：

```bash
export LLM_URL=http://127.0.0.1:8000/v1 LLM_KEY=none
python3 scripts/gateway_check.py --base-url-var LLM_URL --key-var LLM_KEY --model Qwen3-4B
```

用托管的模型时只需换成它的地址和密钥。密钥只放在环境变量里，不要写进文件。

### 第 5 步：翻译实验（模型写 problem 文件）

```bash
GW="python3 scripts/run_gateway.py --base-url-var LLM_URL --key-var LLM_KEY --model Qwen3-4B"

$GW --levels L0 GP L1 L2 L3 L3n L4p --tag my-r1                        # blocksworld + gripper
$GW --levels L0 GP L1 L2 L3 L3n L4p --tag my-r1 --subset floor-tile    # floor-tile
$GW --levels L4 --tag my-r1                                            # 只适用于有思考模式的模型
$GW --levels L0 L2 L3 --thinking --tag my-r1                           # 同上：思考后直接作答 / 在约束下作答
```

| 代号 | 做法 |
|---|---|
| L0 | 不加约束 |
| GP | 把 L2 的语法写进提示，但不强制 |
| L1 / L2 / L3 | 硬约束：通用 PDDL 语法 / 再限定 domain 里的谓词和类型 / 再限定已声明的对象（分两阶段生成） |
| L3n | L3 的朴素切分版本，用来展示切分位置不当造成的失控 |
| L4 | 先用模型自带的思考模式推理，再在 L2 约束下作答 |
| L4p | 先按提示写出分析，再在 L2 约束下作答 |

每题给 4 个示例，温度为 0。结果写入 `experiments/runs/<模型>-k4[-floor-tile]-gw[-think]-<标签>/`。

- **务必加 `--tag`**。不加或者标签重复时，会覆盖同名目录里对应层级的旧结果。
- **每个配置至少跑两次**（如 `my-r1`、`my-r2`）。温度为 0 时，批处理服务的输出仍不完全确定，Qwen4 的任意两次运行有 7–17 题的判定不同。
- 要比较的几组放在同一时间段内跑。托管服务背后的模型可能更换，`meta.json` 会记录服务端标识和日期。

Qwen2.5 系列最早的一批结果（目录名不带 `-gw`）由 `scripts/run_experiment.py` 在本机 GPU 上直接生成；它没有 `--tag`，重跑会覆盖存档。

### 第 6 步：评分、验证和离线对照（CPU，不调用模型）

```bash
RUN=Qwen3-4B-k4-gw-my-r1
PY=.venv-eval/bin/python

$PY scripts/evaluate_run.py experiments/runs/$RUN       # 与标准答案比较：合规率、语义等价率、配对检验
$PY scripts/verify_run.py   experiments/runs/$RUN       # 不看标准答案的验证器：能发现多少错误、有没有误报

# 对照一：给 L0 的输出补括号等后处理，再评分
$PY scripts/postprocess_run.py experiments/runs/$RUN
$PY scripts/evaluate_run.py    experiments/runs/$RUN-postprocessed

# 对照二：门控推理，只让被验证器标记的题改用推理后的答案（参数是目录名，不带路径）
$PY scripts/gated_reasoning.py L4p $RUN
```

顺序不能换：`verify_run.py` 要读 `evaluate_run.py` 的结果，门控要读这两步的结果。

让模型根据检查结果修改答案（反馈修复）需要调用模型，从已有的 L0 答案开始：

```bash
$PY scripts/run_repair.py --from experiments/runs/$RUN --base-url-var LLM_URL --key-var LLM_KEY
$PY scripts/evaluate_run.py experiments/runs/$RUN-repair
```

加 `--critique` 会让模型自查一遍，加 `--verifier semantic` 会把验证器发现的问题也告诉模型；结果目录的后缀相应变为 `-repair-critique`、`-repair-semantic`。

### 第 7 步：端到端与重规划实验

每题依次翻译、验证、规划、执行，失败后把反馈交给模型改写，至多两轮。流程和输出的说明见下一节。

```bash
AGENT=".venv-eval/bin/python scripts/run_agent.py --base-url-var LLM_URL --key-var LLM_KEY --model Qwen3-4B"

# (a) 门控对端到端成功率的影响：有门控和没有门控各跑一次，再逐题配对比较
for s in "" "--subset floor-tile"; do
    $AGENT $s --tag my-r1
    $AGENT $s --tag my-r1 --gate prompted        # 有思考模式的模型还可以用 --gate native
done
.venv-eval/bin/python scripts/compare_gate.py Qwen3-4B prompted -my-r1      # 标签前要带连字符

# (b) 失败后该告诉模型什么：都从标准答案开始，排除翻译错误的影响
$AGENT --translation gold --feedback action --tag my-r1                     # 只说哪个动作失败
$AGENT --translation gold --feedback atoms  --tag my-r1                     # 再说明哪些前置条件不成立
$AGENT --translation gold --feedback full   --tag my-r1                     # 再给一次对相关对象的观察
$AGENT --translation gold --feedback full --revise-grammar none --tag my-r1 # 同上，但改写时不加语法约束
```

结果写入 `experiments/agent/<模型>-…-<标签>/`。floor-tile 在这里只运行描述完好的 50 题。blocksworld 和 gripper 会暗中改动一个事实，100 题中有 97 题适用。

### 第 8 步：得到论文里的数字

```bash
python3 paper/recompute.py                          # 从存档的运行重算论文中的数字
python3 scripts/effect_sizes.py                     # 约束效应的 95% 置信区间
.venv-eval/bin/python scripts/gated_reasoning.py    # 九月存档运行的门控结果
.venv-eval/bin/python scripts/make_figures.py       # 结果图，写入 experiments/figures/
```

这些脚本读取的是固定的存档目录，不会自动包含你新跑的结果；新结果请看第 6、7 步各脚本自己的输出。

| 论文中的表 | 内容 | 对应步骤 |
|---|---|---|
| 表 1、表 8 | 各约束层级的合规率与等价率；重复运行 | 5、6 |
| 表 2 | 硬约束、语法提示、补括号的比较 | 5（L0、GP、L2）、6 的对照一 |
| 表 3 | 约束放在推理之前还是之后 | 5（L4、L4p、`--thinking`） |
| 表 4 | 验证器能发现多少错误 | 6（`verify_run.py`） |
| 表 5 | 翻译阶段的门控推理 | 5（L0、L4、L4p）、6 的对照二 |
| 表 6 | 门控对端到端成功率的影响 | 7(a) |
| 表 7 | 反馈内容对重规划的影响 | 7(b) |

**哪些能精确复现**：从存档输出重新评分，得分和验证器的标记与存档一致，只有报告里的个别说明文字会不同。重新调用模型则不会逐题相同；另外，论文里的 Qwen3.8-27B 在我们的服务器上已经下线，它的结果只能从存档核对。

## 端到端 Agent（自然语言 → 验证 → 最优规划 → 执行 → 重规划，带可审计轨迹）

```bash
# 先完成“实验步骤”第 1–3 步
# 实时：调用网关上的模型
.venv-eval/bin/python scripts/run_agent.py --base-url-var IAH_BASE_URL --key-var IAH_API_KEY \
    --domain blocksworld --cell explicit --limit 5 [--gate native]
# 离线：回放 run_loop.py 记录下的模型输出（不需要密钥）
.venv-eval/bin/python scripts/run_agent.py --replay experiments/runs/Qwen3.8-27B-FP8-k4-loop
```

每道题依次经过：LLM 翻译 → 不看答案的符号验证（domain 符合性、状态不变量、可解性、floor-tile 描述核对；`--gate` 时被标记的题先推理再作答）→ Fast Downward `astar(lmcut())` 求**最优**计划 → 在真实世界（标准答案的初始状态，blocksworld / gripper 再暗中改动一个事实；抽象描述题先按同构把对象重命名为模型的叫法，`docode/align.py`）中逐步执行 → 某步失败时，已执行的步骤不撤销，把为假的前置条件、一次局部观察和“预期当前状态”交给模型，在 L2 语法约束下改写；计划走完却没达成模型自己的目标时同样反馈；改写若被验证器否决，则把验证结果发回去再改 → 从当前真实状态重新规划。

输出在 `experiments/agent/<运行名>/`：每题一份 `task-<id>.md`，内容包括输入、生成的 problem、验证表、最优计划及其中文动作说明、计划在 Agent 信念下的逐步证明（每条前置条件来自初始状态还是第几步的效果）、真实执行轨迹、反馈与改写 diff；另有 `summary.md` 和 `episodes.jsonl`。轨迹由 domain 的动作定义按符号推导生成，不经过模型（`docode/trace.py`、`docode/narrate.py`）。

## 支持的 PDDL 范围

problem 文件：有类型或无类型的 `:objects`；`:init` 中的正原子；由 `and` / `or` / `not` 组成的目标。
不支持：数值流、量词（`forall` / `exists`）、`imply`、`:metric`、`(either ...)` 类型的对象声明。遇到这些会明确报 `unsupported_construct`，不会静默出错。

语法不能防住的：重复声明同一个对象；以及一切语义错误（事实写错、漏写、目标写反）——这些需要与标准答案对比才能发现。
