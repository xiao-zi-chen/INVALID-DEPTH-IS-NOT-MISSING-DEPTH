# Outreach kit

This folder contains truthful, reusable drafts for sharing **Invalid Depth Is Not Missing Depth**. They are drafts only. Publish them from the author's own account after checking the final wording and the current paper status.

## Canonical links

- Project site: https://xiao-zi-chen.github.io/INVALID-DEPTH-IS-NOT-MISSING-DEPTH/
- arXiv: https://arxiv.org/abs/2612.37311
- Code: https://github.com/xiao-zi-chen/INVALID-DEPTH-IS-NOT-MISSING-DEPTH
- Interactive demo: https://xiao-zi-chen.github.io/INVALID-DEPTH-IS-NOT-MISSING-DEPTH/demo.html
- Short video: https://xiao-zi-chen.github.io/INVALID-DEPTH-IS-NOT-MISSING-DEPTH/assets/proxfill-demo.mp4

## X / Twitter single post

> We released **ProxFill: Invalid Depth Is Not Missing Depth** (ICLR 2027). The paper shows how encoding invalid RGB-D as XYZ=(0,0,0) can confound frozen unseen-object segmentation pipelines, and evaluates a training-free local XYZ intervention.
>
> Paper: https://arxiv.org/abs/2612.37311
> Code + demo: https://xiao-zi-chen.github.io/INVALID-DEPTH-IS-NOT-MISSING-DEPTH/
>
> #RGBD #ComputerVision #3DVision

## X / Twitter thread

1. Invalid depth is not a measurement of zero. We study the input convention used by common RGB-D unseen object instance segmentation pipelines and its effect on robustness evaluation.
2. ProxFill copies one nearby valid XYZ triplet into an invalid pixel within a distance gate. It is post-acquisition, training-free, and leaves measured points untouched.
3. The project includes fixed-checkpoint controls, structured missing-depth corruption, an interactive Figure 3 replay, an offline paired viewer, and an auditable reproduction script.
4. Read the paper and inspect the code: https://arxiv.org/abs/2612.37311 · https://github.com/xiao-zi-chen/INVALID-DEPTH-IS-NOT-MISSING-DEPTH

## Short Chinese post

> 我们发布了 ICLR 2027 论文《Invalid Depth Is Not Missing Depth》。论文分析 RGB-D 管线把无效深度编码为 XYZ=(0,0,0) 时产生的输入表示混淆，并提出无需训练的局部 XYZ 处理。项目主页、交互演示、结果查看器和复现脚本均已公开：
> https://xiao-zi-chen.github.io/INVALID-DEPTH-IS-NOT-MISSING-DEPTH/

## Media alt text

“Five-column RGB-D qualitative comparison showing RGB, no depth return, ground truth, published handling, and ProxFill predictions across three OSD frames.”

Avoid describing the result as universal or sensor-independent. The paper scopes the strongest claim to the evaluated frozen pipelines and missingness regimes.

