# 阅读清单

由 `python3 papers/fetch.py` 生成；标题和作者来自 arXiv 官方接口。PDF 不纳入 git，换机器后重新运行脚本即可。
发表出处一栏是人工填写的，引用前请以论文首页或 ACL Anthology / 会议官网为准。

## A. 开题前精读（9/29 之前）

| 编号 | 论文 | 作者 | 出处 | 文件 | 为什么读、读什么 |
|---|---|---|---|---|---|
| A1 | [LLM+P: Empowering Large Language Models with Optimal Planning Proficiency](https://arxiv.org/abs/2304.11477) | Liu et al. | arXiv 2023 | `A1-llm-plus-p-2304.11477.pdf` | 整条管线的原型：LLM 把自然语言翻成 PDDL problem，交给经典规划器求解。我们的 L0 基线就是它。重点读方法节和实验设置。 |
| A2 | [Planetarium: A Rigorous Benchmark for Translating Text to Structured Planning Languages](https://arxiv.org/abs/2407.03321) | Zuo et al. | NAACL 2025 | `A2-planetarium-2407.03321.pdf` | 主数据集和主指标（语义等价性）的来源。重点：等价性怎么判定；GPT-4o 的 96% 可解析 / 94% 可求解 / 25% 语义正确。 |
| A3 | [On the Limit of Language Models as Planning Formalizers](https://arxiv.org/abs/2412.09879) | Huang et al. | ACL 2025 | `A3-limit-of-formalizers-2412.09879.pdf` | 错误类型分析；弱模型普遍死于语法错误；把 constrained decoding 列为未来方向——开题里'研究空白'的直接依据。 |
| A4 | [Unifying Inference-Time Planning Language Generation](https://arxiv.org/abs/2505.14763) | Kagitha et al. | arXiv 2025 | `A4-unifying-inference-time-2505.14763.pdf` | PDDL 语法约束解码目前唯一的已有结果（BlocksWorld 持平、Logistics 归零），也是最强基线（中间表示、求解器反馈）的来源。 |
| A5 | [Grammar-Constrained Decoding for Structured NLP Tasks without Finetuning](https://arxiv.org/abs/2305.13971) | Geng et al. | EMNLP 2023 | `A5-gcd-geng-2305.13971.pdf` | 约束解码的基础论文。读懂'每一步屏蔽不合法 token'的机制，以及按输入生成语法（input-dependent grammar）的概念。 |

## B. 方法相关：约束解码（开题前读摘要和方法节，10 月精读）

| 编号 | 论文 | 作者 | 出处 | 文件 | 为什么读、读什么 |
|---|---|---|---|---|---|
| B1 | [Type-Constrained Code Generation with Language Models](https://arxiv.org/abs/2504.09246) | Mündler et al. | PLDI 2025 | `B1-type-constrained-codegen-2504.09246.pdf` | 超越上下文无关语法、做类型约束的代表作（代码生成）。我们的 L3 是它在规划语言上的类比。 |
| B2 | [Decode-Time Grammars: Constrained LLM Generation over a Refinement Order of Grammar Fragments](https://arxiv.org/abs/2607.18357) | Zhang et al. | arXiv 2026 | `B2-decode-time-grammars-2607.18357.pdf` | 与 L3 机制最接近的工作：前文声明的符号进入后文语法（SQL / P4 等）。必须引用并说清差异。 |
| B3 | [CRANE: Reasoning with constrained LLM generation](https://arxiv.org/abs/2502.09061) | Banerjee et al. | ICML 2025 | `B3-crane-2502.09061.pdf` | 约束会损害推理；先自由推理、再约束输出。我们 L4 的依据。 |
| B4 | [Grammar-Aligned Decoding](https://arxiv.org/abs/2405.21047) | Park et al. | NeurIPS 2024 | `B4-grammar-aligned-decoding-2405.21047.pdf` | 从理论上解释约束解码为什么会扭曲模型的输出分布。RQ3 的依据。 |
| B5 | [Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of Large Language Models](https://arxiv.org/abs/2408.02442) | Tam et al. | EMNLP 2024 Industry | `B5-let-me-speak-freely-2408.02442.pdf` | 格式约束降低推理表现的实证研究。RQ3 的依据。 |
| B6 | [Guiding LLMs The Right Way: Fast, Non-Invasive Constrained Generation](https://arxiv.org/abs/2403.06988) | Beurer-Kellner et al. | ICML 2024 | `B6-domino-2403.06988.pdf` | 约束与模型的分词习惯不对齐会扭曲生成；约束应当'最小侵入'。我们在 L3 阶段边界上观察到的现象 A 属于这一类，必须引用并说清区别。 |

## C. 背景与相关工作（写开题动机和相关工作时查阅）

| 编号 | 论文 | 作者 | 出处 | 文件 | 为什么读、读什么 |
|---|---|---|---|---|---|
| C1 | [LLMs as Planning Formalizers: A Survey for Leveraging Large Language Models to Construct Automated Planning Models](https://arxiv.org/abs/2503.18971) | Tantakoun et al. | Findings of ACL 2025 | `C1-formalizers-survey-2503.18971.pdf` | 本方向的综述。不用通读，写相关工作时按图索骥。 |
| C2 | [LLMs Can't Plan, But Can Help Planning in LLM-Modulo Frameworks](https://arxiv.org/abs/2402.01817) | Kambhampati et al. | ICML 2024 | `C2-llm-modulo-2402.01817.pdf` | 'LLM 不能规划，但能帮助规划'的立场论文。开题动机部分的核心引用。 |
| C3 | [LLMs Still Can't Plan; Can LRMs? A Preliminary Evaluation of OpenAI's o1 on PlanBench](https://arxiv.org/abs/2409.13373) | Valmeekam et al. | arXiv 2024 | `C3-lrm-o1-planbench-2409.13373.pdf` | 推理模型（o1）在规划上改变了什么、没改变什么。用来回应'现在的模型已经会规划了'这类质疑。 |
| C4 | [Language Model as Planner and Formalizer under Constraints](https://arxiv.org/abs/2510.05486) | Huang et al. | arXiv 2025 | `C4-cope-constraints-2510.05486.pdf` | 只加一句自然语言约束，规划和形式化的表现就普遍减半。说明问题远未解决。 |
| C5 | [Leveraging Pre-trained Large Language Models to Construct and Utilize World Models for Model-based Task Planning](https://arxiv.org/abs/2305.14909) | Guan et al. | NeurIPS 2023 | `C5-guan-world-models-2305.14909.pdf` | 让 LLM 生成 domain 文件的代表作。我们不做这个设定，但相关工作里要提。 |
| C6 | [Language Models as Higher-Order Planning Formalizers](https://arxiv.org/abs/2603.23844) | Jiang et al. | arXiv 2026 | `C6-higher-order-formalizers-2603.23844.pdf` | 指出现有基准题目与 PDDL 一一对应、过于简单；大规模问题上直接生成会失败。 |
| C7 | [Dynamic Planning with a LLM](https://arxiv.org/abs/2308.06391) | Dagan et al. | arXiv 2023 | `C7-llm-dp-2308.06391.pdf` | LLM + 符号规划器的闭环重规划（ALFWorld）。重规划实验 的背景。 |
| C8 | [Iterative Formalization and Planning in Partially Observable Environments](https://arxiv.org/abs/2505.13126) | Gong et al. | Findings of ACL 2026 | `C8-pddlego-plus-2505.13126.pdf` | 部分可观测环境下的迭代形式化（PDDLego+）。做重规划实验 之前读。 |
| C9 | [Leveraging Environment Interaction for Automated PDDL Translation and Planning with Large Language Models](https://arxiv.org/abs/2407.12979) | Mahdavi et al. | NeurIPS 2024 | `C9-env-interaction-pddl-2407.12979.pdf` | 用环境交互的反馈迭代修正 LLM 生成的 PDDL。重规划实验 的背景。 |

## D. 2026 年的直接竞争工作（读摘要，知道别人做到哪了）

| 编号 | 论文 | 作者 | 出处 | 文件 | 为什么读、读什么 |
|---|---|---|---|---|---|
| D1 | [Toward Secure and Reliable PDDL Formalization of Large Language Models with Planner-in-the-Loop Feedback](https://arxiv.org/abs/2606.29700) | Jiang et al. | arXiv 2026-06 | `D1-planner-in-the-loop-2606.29700.pdf` | 规划器反馈 + 微调（LoRA / DPO）做 NL→PDDL。走的是训练路线，与我们的解码路线互补。 |
| D2 | [Training the Orchestrator: A Supervised Approach to End-to-End PDDL Planning with LLM Agents](https://arxiv.org/abs/2606.21740) | Mangannavar et al. | arXiv 2026-06 | `D2-training-the-orchestrator-2606.21740.pdf` | 监督训练一个端到端 PDDL 规划的调度模型。 |
| D3 | [From Solver Feedback to Faithful Plans: Multi-Role Reinforcement Learning for Symbolic Planning](https://arxiv.org/abs/2608.21897) | Zhang et al. | arXiv 2026-08 | `D3-multi-role-rl-2608.21897.pdf` | 用求解器反馈做多角色强化学习，无需人工标注。 |
| D4 | [Grounded Evaluation and Repair for NL-to-PDDL Problem Generation](https://arxiv.org/abs/2609.09898) | Rosa et al. | arXiv 2026-09 | `D4-grounded-eval-repair-2609.09898.pdf` | 指出'可解析、可求解'不等于'忠实于原意'；结构化修复。与我们对评测指标的立场一致。 |
