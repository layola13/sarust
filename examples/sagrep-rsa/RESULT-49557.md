# RESULT — muse 49557 段 (2026-12-12)

派段原文：「ruili下一段rsa性能平方根因与-i超时开段。」
结论先行：**没有平方项**。1–100MB 缩放全程线性（倍增比
1.4–2.2），-i 100MB 超时是常数因子过大：搜索原语
`contains`/`split` 降级到 sa_std 运行时 extern
`sa_string_index_of`（逐位置 mem.eql 朴素扫描），在 sagrep
构建链的 Debug 版 sa 下 miss 扫描约 67ns/字节，是最大单项
成本。修法在 rust2asm 前端：新增字节扫描 helper
`rsa_str_index_of`（__slice_view 逐字节，约 8ns/字节量级），
`.contains()` 与 `.split()` 单/多分隔符两臂改道该 helper，
语义不变、不扩子集。修后 -i 100MB 输出形 30.0s -> 9.6s
（30s timeout 内，rg 同格 0.375s，比值 25.6x）；plain
100MB -c 16.5s -> 3.0s，输出形 21.2s -> 8.4s。
证据口径：盘上产物、提交号、ls-remote 核头、全链真跑读数。
构建链同 49482：rust2asm（本段分支 rust2asm-perf-49557
f33845d，基底 rust2asm-ascii-lower-49416 e960ef3f）--emit-sla
-> Rust CLI sla build-exe（cwd /root、SLA_STD_DIR=
/media/vdb/sa_all/sla/sla_std、SA_STD_DIR 与 PATH 首位 sa
均为 sci read-dir-gate-49416 ac1fac1 独立 worktree 的
Debug 自建；无 policy --files rc2 error 10 校验门控在位）。
运行口径 SA_POLICY_ALLOW_ALL=1，stdout 丢弃计时；机器
8 核、load average 约 7.4–8.7（他段并行），读数含争用，
不外推。语料：64 字节/行全命中（每行含 needle），
MB = 1,000,000 字节（100MB = 1,562,500 行），与 49482
八格高命中语料同族。sagrep.rsa 本段未改（863 行 md5
8dd3c8dc3d944120662a467126fe8085）；sagrep.sla 891 -> 934
行 md5 5d0f902a541aae5389ef4d1ae62270a3。

## 1. 缩放测量（修前，基线二进制）

| MB | plain -c | -i -c | plain 输出 | -i 输出 |
|---|---|---|---|---|
| 1 | 0.268 | 0.168 | 0.267 | 0.316 |
| 2 | 0.366 | 0.366 | 0.482 | 0.569 |
| 4 | 0.819 | 0.674 | 0.918 | 1.226 |
| 8 | 1.374 | 1.373 | 1.724 | 2.329 |
| 16 | 2.478 | 2.638 | 3.382 | 4.529 |
| 32 | 5.095 | 5.457 | 7.158 | 8.677 |
| 64 | 10.006 | 10.829 | 13.171 | 18.956 |
| 100 | 16.469 | 16.871 | 21.185 | 30.001 |

倍增比全程 1.37–2.24，无超线性拐点；-i 输出形在 100MB
恰压 30s 线（49482 八格 load 争用下超时，本段单跑
30.001s）。即「平方根因」不成立，是线性大常数：
plain -c 约 10.5us/行。

## 2. 阶段探针（32MB，500,000 行，修前 -> 修后）

最小 .rsa 探针隔离阶段（read / +binary contains("\0") /
+split 切行 / +逐行 contains / +整文折叠 / 折叠+切行+匹配 /
+命中 Vec push / +逐行 println）：

| 探针 | 修前 | 修后 |
|---|---|---|
| p_read | 0.566 | 0.518 |
| p_binary（整文 contains "\0"） | 2.725 | 0.567 |
| p_split | 2.281 | 0.821 |
| p_contains | 3.190 | 0.920 |
| p_fold（整文 to_ascii_lowercase） | 0.820 | 0.768 |
| p_fold_split_contains | 4.191 | 1.070 |
| p_pushhit | 3.387 | 0.818 |
| p_print | 5.874 | 2.276 |

分解（修前 32MB plain -c 5.10s）：读文件 0.57、二进制
整文扫描 +2.16（最大单项，42%）、split 切行 +1.71、
逐行 contains +0.91，合计与实测吻合。整文折叠仅 +0.25，
不是 -i 超时主因（49416 嫌疑面排除）；-i 输出形多出的
是第二遍 split + 逐行 println。根因定位：
`sa_string_index_of`（sci src/runtime/sa_std/string.zig
逐位置 std.mem.eql）在 Debug 运行时下 miss 扫描约
67ns/字节；contains 与 split 两臂都经它。SLA/SA 本体
语义未动，绕法在前端 helper 层（同 ASCII_LOWER_HELPER
先例）。

## 3. 修法（rust2asm 前端，分支 rust2asm-perf-49557）

提交 f33845d36864d29ea7e9a96163d5a538df3be4a1（基底
e960ef3f，仅 rust2asm/src/lower.rs +107/-89），已推
sarust 远端并 ls-remote 核头一致。
- 新增 INDEX_OF_HELPER `rsa_str_index_of(s, ndl, from)
  -> i64`：__slice_view 逐字节朴素搜索，首字节过滤；
  契约与 extern 一致（首个 >=from 的下标、miss -1、
  空 needle 返回 from 钳制到 len）。
- `.contains()` 改道 helper（Str view 形参，含 RawBuf
  的 STRING_BUF_AS_STR 形）；scan 不再为 contains/split
  置 uses_str_wrap（trim 仍用 wrap extern，不受影响）。
- split 单/多两臂改道 helper；另加空分隔符守卫
  （动态空 sep 旧形 index_of 返回 from 不前进会死循环，
  字面空 sep 本就走 empty 臂；守卫返回 [s]，登记于此）。
- 死函数 str_ptr_len_parts 删除；相关单测断言更新
  （contains/split 改断言 helper 存在 + wrap import 缺席）。
- lib 测试 538/538 全过（与基底同数）。
- 边缘语义探针真跑：contains 空 needle/超长 needle/
  空 haystack/&String needle、split "::" 连续分隔符与
  尾分隔符、"," 前导/连续/尾、miss 分隔符，均与 Rust
  语义一致。

## 4. 修后缩放与 100MB

| MB | plain -c | -i -c | plain 输出 | -i 输出 |
|---|---|---|---|---|
| 1 | 0.067 | 0.068 | 0.116 | 0.115 |
| 2 | 0.115 | 0.115 | 0.216 | 0.216 |
| 4 | 0.167 | 0.166 | 0.418 | 0.418 |
| 8 | 0.265 | 0.316 | 0.667 | 0.920 |
| 16 | 0.566 | 0.668 | 1.271 | 1.629 |
| 32 | 0.918 | 1.171 | 2.526 | 3.080 |
| 64 | 2.193 | 2.283 | 5.203 | 6.819 |
| 100 | 3.029 | 4.023 | 8.356 | 9.605 |

100MB 对照 rg 14.1.0 同机单跑：rg -c 0.219s（plain -c
比值 13.8x）、rg -i 输出 0.375s（-i 输出比值 25.6x）、
rg plain 输出 0.219s（比值 38.2x）。-i 100MB 已在 30s
内（9.6s）；仍慢 rg 1 个数量级以上，未超越 rg。
剩余大项：逐行 println（32MB 探针 +1.45s/50 万行，
约 2.9us/行，format+write 形）与读文件/切行/匹配的
线性常数；输出批量化需 push_str/批量写表面，未立，
登记待裁。

## 5. 对拍（stdout 逐字节 + rc，allow-all，复用
49482 套件换新二进制）

- match15 15/15、recursive9 9/9、-i 13/15（2 既有
  DIFF：i_binary 诊断通道、i_nonascii_café 非 ASCII
  不折叠）、前缀 14/14（8+6）、--files 8/8 + 不存在
  路径 rc2（49482 口径 9/9 含该项）。五组不回归。
- 门控不回归：无 policy --files/-r 均 rc2 error 10。

## 6. 交卷刷新

- sarust `sagrep-rsa-submit-49267`（examples/sagrep-rsa）
  与 sala 同名分支（demos/grep-rsa）刷入新 sagrep.sla
  + 本文件，PACKAGE-NOTE 增 refresh5 节；sagrep.rsa
  未变。提交号与 ls-remote 核头见汇报。
- 本文件落 /media/vdb/ruili/sagrep-rsa/RESULT-49557.md；
  sagrep.sla 同步该目录。

## 7. 遗留登记（未擅自改）

- 逐行 println 约 2.9us/行是输出形剩余最大项；批量
  输出需新表面（push_str/批量写），待 muse 裁是否立形。
- sa_string_index_of 本体（sci sa_std）朴素扫描 +
  Debug 构建放大常数；其他前端/程序经 wrap extern
  仍吃此成本，是否在 sci 侧优化（如 memchr 首字节）
  待裁，本段只在 rust2asm 前端绕开。
- 动态空分隔符 split 守卫返回 [s]（旧形死循环）；
  与 Rust 空 sep 逐字切分语义不同，字面空 sep 仍走
  empty 臂正确形，动态形待登记裁定。
- -i 非 ASCII 不折叠、eprintln 诊断通道、sla_env_argc、
  空 argv 丢弃、插件版 sa format 视图 CodegenError、
  --files 无操作数形、read_dir 台账 stage、Windows
  w05、sla 委托 PATH sa 的校验：既有缺口未动。
