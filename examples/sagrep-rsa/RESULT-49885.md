# RESULT — muse 49885 段 (2026-12-12)

派段原文：「ruili下一段扫描核memchr批量表面。」
结论先行：**memchr 批量表面落地（前端 helper 改道，语义不变、
不扩子集表面）**。100MB 全命中（同轮三方、min of 5、
load 12.1 -> 11.1，他段并行争用大，读数含争用不外推）：
plain 输出 2.526s（基线 2.632，rg 0.217，11.6x）、
-i 输出 3.025s（基线 3.126，rg 0.366，8.3x）、
plain -c 1.219s（基线 1.419，rg 0.165，7.4x）、
-i -c 1.378s（基线 1.520，rg 0.316，4.4x）、
plain -n 2.883s（基线 3.245，rg 0.317，9.1x）、
stdin plain 输出 2.387s（基线 2.831，rg 0.216，11.0x）、
stdin plain -c 1.392s（基线 1.624，rg 0.166，8.4x）。
stdin -i 输出 3.536 vs 基线 3.278（中位 3.79 vs 3.70，
load 噪声内，未见收益，如实记）。仍慢于 rg，未超越。
对照 49831 基线读数（load 9.8–11.7）：plain 2.638 -> 2.526、
-i 3.245 -> 3.025。
证据口径：盘上产物、提交号、ls-remote 核头、全链真跑读数。
构建链同 49831：rust2asm（本段分支 rust2asm-memchr-49885
e98f083，基底 rust2asm-stdin-i-49831 1305546）--emit-sla ->
Rust CLI sla build-exe（cwd /root、SLA_STD_DIR=
/media/vdb/sa_all/sla/sla_std、SA_STD_DIR 与 PATH 首位 sa
均为 sci read-dir-gate-49416 ac1fac1 独立 worktree 的 Debug
自建；无 policy --files/-r rc2 error 10 校验门控在位）。
运行口径 SA_POLICY_ALLOW_ALL=1，stdout 丢弃计时；语料同
49557 起：64 字节/行全命中，MB = 1,000,000 字节。
sagrep.rsa 863 -> 858 行（line_matches 内联，见 §2）；
sagrep.sla 1196 -> 1494 行（memchr/contains helper +
split 内联扫描发射）。

## 1. 成本分解（32MB / 100MB 探针，min of 5）

32MB（500,000 行，load 约 10.3）：读 0.165、+整文 NUL
contains 0.215（+0.050）、split 切行计数 0.369（+0.204）、
split+逐行 contains 0.466（contains +0.097）、整文折叠
0.266（+0.101）、折叠+split+contains 0.517；
sagrep -c 全形 0.466、输出全形 0.919、-i 输出 1.119。
100MB（1,562,500 行，load 约 11.5–12.7）变体探针：
读 0.468、split+contains 现形 1.42–1.52、
lean memchr split 1.320、hoisted 内联 split 1.122–1.220、
lean contains 单改 1.371、lean 两改 1.324、
整文 find 跳行 1.175、全融合内联 split+contains 0.667。
定位：逐行 helper 调用设置（slice view 构造、除法、
broadcast 乘法）是扫描核最大单项，压过 SWAR 字扫描本体；
两次逐行调用（split 一次 + contains 一次）合计约
0.6–0.9s/100MB。全融合形（0.667）无原生表面可表达，
登记待裁（见 §5），本段不发明表面。

## 2. 定形（rust2asm 前端 lower.rs，仅此一文件 +281/-13）

提交 e98f08315813232cd4e831d7a7a11a6572bbf355（基底
1305546），已推 sarust 远端并 ls-remote 核头一致。
lib 测试 547/547（546 + 1 新 memchr 发射形；5 处既有
断言随改道更新）。
- `rsa_memchr(s, byte, from)` 批量 helper：单字节 SWAR
  （未对齐 u64 视图 haszero 掩码，候选字逐字节验证，
  尾部逐字节），合同为首个 >= from 下标 / -1。
- `rsa_str_contains(s, ndl)` lean helper：`.contains()`
  改道至此（旧形 index_of >= 0）；空针 true、超长针
  false、单字节针走 rsa_memchr、多字节针 SWAR 首字节
  且省去 last/8 除法（候选循环钳制 last+1）。
- `rsa_str_index_of` 单字节针改道 rsa_memchr，并省
  wlast 除法；合同不变（空针钳制、-1、首下标）。
- streaming split 单字节字面分隔符（ASCII 单 rune，
  含 '\n'、','、char 形）hoisted 内联 memchr：view/
  word 视图/broadcast/字数在循环外绑一次，逐 part
  内联 SWAR 扫描，不再逐行调用 helper。接收者视图
  只绑一次、游标 body 前推进，break/continue/return
  语义同 49710 streaming 形。多字节单 rune（如 'é'）
  与多 rune 分隔符保持 index_of 调用形（其单字节针
  已改道 memchr）；collect()/next() 形不变，走 collect
  helper -> index_of -> memchr。
- sagrep.rsa 最小改：删除 line_matches 包装 fn，plain
  scan 直接 line.contains(pattern)（省逐行一层调用）；
  其余未动。858 行。

偏差面登记：hoisted 内联仅单字节字面分隔符可用
（分隔符本就只收字面量，既有子集形）；其余分隔符
走 helper 调用形，语义一致、仅性能差。无新 rsa
表面、无语法变化、宏系统仍响亮拒绝、stable only。

## 3. 验证

- lib 547/547。
- 对拍五组（49710 套件换新二进制）：match15 15/15、
  recursive9 9/9、-i 13/15（2 既有 DIFF：i_binary
  诊断通道、i_nonascii_café 非 ASCII 不折叠）、
  前缀 14/14（8+6）、--files 8/8；无 policy
  --files/-r 仍 rc2 error 10。不回归。
- stdin 专项 18 格：与基线逐字节 + rc 18/18 全等；
  与 GNU 16/18（2 既有 binary 诊断通道 DIFF）。
- 边缘 105 格（空文件、仅换行、无尾换行、命中行首/
  行尾、200KB 长行、CRLF、NUL、多空行、8 字节边界、
  模式偏移 0–20、模式长 0/1/2/3/5/6/7、-i 折叠
  边界、UTF-8、stdin 四形）：与基线 105/105 全等；
  与 GNU 98/105，7 DIFF 均为既有（binary 诊断通道
  5、空模式 2），基线同形。
- split 各臂真跑探针：单字节/多 rune/char 分隔符、
  空接收者、break/continue、嵌套 split、空针/超长针/
  单字节针 contains 全对。

## 4. 100MB（全命中语料，stdout 丢弃）

同轮三方 min of 5（load 12.1 -> 11.1）：

| 形 | 新 | 基线（49831 形） | rg | 比值 |
|---|---|---|---|---|
| plain 输出 | 2.526 | 2.632 | 0.217 | 11.6x |
| -i 输出 | 3.025 | 3.126 | 0.366 | 8.3x |
| plain -c | 1.219 | 1.419 | 0.165 | 7.4x |
| -i -c | 1.378 | 1.520 | 0.316 | 4.4x |
| plain -n | 2.883 | 3.245 | 0.317 | 9.1x |
| -i -n | 3.733 | 3.831 | 0.467 | 8.0x |
| stdin plain 输出 | 2.387 | 2.831 | 0.216 | 11.0x |
| stdin -i 输出 | 3.536 | 3.278 | 0.315 | 11.2x |
| stdin plain -c | 1.392 | 1.624 | 0.166 | 8.4x |
| stdin -i -c | 1.623 | 1.872 | 0.318 | 5.1x |

收益集中在 -c/-n/stdin plain 形（扫描占比高）；
输出形受 BufWriter append+write 与读 runtime 本体
（约 0.47s/100MB）压制。stdin -i 输出未见收益
（中位同基线，load 噪声）。仍慢 rg 约一个数量级，
未超越 rg。

## 5. 交卷刷新

- sarust `sagrep-rsa-submit-49267`（examples/sagrep-rsa）
  与 sala 同名分支（demos/grep-rsa）刷入新 sagrep.rsa +
  sagrep.sla + 本文件，PACKAGE-NOTE 增 refresh9 节。
  提交号与 ls-remote 核头见汇报。
- 本文件落 /media/vdb/ruili/sagrep-rsa/RESULT-49885.md；
  sagrep.rsa / sagrep.sla 同步该目录。

## 6. 遗留登记（未擅自改）

- 全融合 split+contains 内联探针 0.667s/100MB（现形
  1.42–1.52、hoisted split 后约 1.22）：无原生 Rust
  表面表达此融合（闭包/filter 未立、match_indices
  未立）；是否立原生形（如 match_indices streaming
  或 lines 形）登记待 muse 裁，本段未发明。
- 逐行 contains 调用设置仍在（lean 后约 0.1s 收益）；
  pattern broadcast 跨行 hoist 需表面或融合形，同上。
- 输出 append+write 与读 runtime 本体为输出形大项，
  非本段扫描核范围。
- 空模式与 GNU 不同、binary 诊断通道、-i 非 ASCII
  不折叠、开区间切片未立、切片视图生命周期未强制、
  stdin 末拷贝、BufWriter 偏差面、push_str 本体、
  SLA fmt 整数、eprintln 诊断通道、sla_env_argc、
  空 argv 丢弃、插件版 sa format 视图 CodegenError、
  read_dir 台账 stage、Windows w05、sla 委托 PATH
  sa 校验：既有缺口未动。
