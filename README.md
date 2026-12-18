# GrillMyRepo

**让 AI 拷打你的项目。** · [English](README.en.md)

在 Codex 里打开一个本地项目，练习讲清楚代码做了什么、为什么这样设计、换个输入会怎样。面试官每次只问一题，反馈会指向具体文件、函数和行号。

## 直接开练

安装后在 Python 项目里输入 `$grill-my-repo`。想用随附示例，在本仓库输入 `$grill-my-repo 用 examples/checkout 做挖空练习`。

**题目**　库存刚好够时可以下单。数量必须为正，找不到商品时按零库存处理。你会怎样补全条件？

```python
def reserve(stock, sku, units):
    if ____:
        raise ValueError("invalid quantity or insufficient stock")
    stock[sku] -= units
```

只需回复一个条件表达式。假如你把库存刚好够也判成失败，反馈会指出具体反例。

> 通过 3/4。库存 2，购买 2。原实现允许下单，你的条件会拒绝。再试一次？

结束时输入“结束练习”，查看本轮各模块通过用例数和提示情况。输入“导出 HTML 报告”会在用户目录的 `~/.grill-my-repo/` 生成独立网页。

自动验证需要 Python 3.10+。脚本读取真实 if 条件，用合成数据比较两个表达式的分支结果。支持比较、布尔运算、索引、len 和字典 get 等常见写法。通过只代表所选样例匹配。脚本不会运行项目或任意答案代码。暂不支持的语法可以手动讲评。

## 也可以做口述面试

在本仓库根目录安装 Skill，打开新的 Codex 会话，输入

```text
$grill-my-repo 用 examples/checkout 面试我，先从支付失败问起。
```

> **面试官**　库存有 4 盒茶，用户买 2 盒，支付接口抛出 TimeoutError。此时库存还剩多少？
>
> **我**　剩 4 盒，失败会把库存加回来。
>
> **面试官**　超时这条路径答对了。[orders.py 第 10–17 行](examples/checkout/orders.py#L10-L17) 的 checkout 只捕获 TimeoutError。如果支付接口抛出 ValueError，库存会剩多少？

<details>
<summary>展开看第二题的答案</summary>

还剩 2 盒。reserve 已经扣减库存，ValueError 会跳过恢复分支向外传播。现有测试覆盖成功和超时。可以补一个支付函数抛出 ValueError 的测试，在捕获异常后检查库存。至于业务上是否应该直接恢复，要先确认支付是否可能已经完成。

</details>

## 安装

从下载或克隆的仓库根目录执行。只复制 Skill 目录，示例和测试留在原处。已有同名安装时请先检查旧版本。

**PowerShell**

```powershell
$base = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { "$HOME/.codex" }
New-Item -ItemType Directory -Force "$base/skills" | Out-Null
if (!(Test-Path "$base/skills/grill-my-repo")) {
    Copy-Item -Recurse ./skills/grill-my-repo "$base/skills/"
}
```

**macOS / Linux**

```sh
base="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$base"
[ -e "$base/grill-my-repo" ] || cp -R skills/grill-my-repo "$base/"
```

## 换成自己的项目

在目标仓库打开 Codex，任选一条开始。

| 想练什么 | 输入 |
| --- | --- |
| 实战追问 | `$grill-my-repo 从一次请求的入口开始，追问我异常处理。` |
| 严格面试 | `$grill-my-repo 先别提示，等我说结束时再统一纠错。` |
| 核对简历 | `$grill-my-repo 我说项目支持支付重试，帮我对照代码检查这句话。` |
| 记录进度 | `$grill-my-repo 结束面试，总结并保存薄弱项。` |
| 下次复习 | `$grill-my-repo 读取上次记录，换个场景考我。` |

## 数据与边界

- 默认只在会话中反馈。明确要求保存时，复习卡写到用户目录下的 `~/.grill-my-repo/practice.db`，按项目绝对路径的哈希区分。移动项目会产生新记录组。数据库未加密，删除该文件会清空所有项目的复习卡。
- Skill 通过 Codex 读取源文件，不自动运行目标代码。代码片段会进入模型上下文，请只使用获准处理的项目。源码本身无法证明个人贡献或线上指标。
- 可选脚本使用 Python 3.10+ 标准库。源码导航支持 Codex 能读取的语言，额外的 AST 索引仅支持 Python，跳过隐藏目录和超过 512 KB 的文件。

## 本地验证

```sh
python -m unittest discover -s tests -v
python -m unittest discover -s examples/checkout -v
```

脚本测试检查静态扫描、异常文件处理、复习排序和项目隔离。对话效果可用上面的示例手动验证，具体措辞因模型而异。
