# RESULT — muse 49710 段 (2026-12-12)

派段原文：「ruili下一段rsa扫描核优化。」
结论先行：**扫描核四处前端降级改道落地，语义不变、不扩子集**。
100MB 全命中（同轮三方、min of 5、load 7.3–8.5）：
plain 输出 3.633 -> 2.639s（rg 0.215，12.3x）、
-i 输出 5.148 -> 3.428s（rg 0.366，9.4x）、
plain -c 2.785 -> 1.521s（rg 0.165，9.2x）、
-i -c 3.579 -> 1.575s（rg 0.267，5.9x）、
plain -n 3.637 -> 3.025s（rg 0.317，9.5x）。
低 load 轮（约 5.2）plain 输出 2.28s、-i 输出 3.18s、
plain -n 2.48s。仍慢于 rg，未超越。
证据口径：盘上产物、提交号、ls-remote 核头、全链真跑读数。
构建链同 49623：rust2asm（本段分支 rust2asm-scan-49710
425b314，基底 rust2asm-batch-output-49623 3059626）
--emit-sla -> Rust CLI sla build-exe（cwd /root、SLA_STD_DIR=
/media/vdb/sa_all/sla/sla_std、SA_STD_DIR 与 PATH 首位 sa
均为 sci read-dir-gate-49416 ac1fac1 独立 worktree 的 Debug
自建；无 policy --files/-r rc2 error 10 校验门控在位）。
运行口径 SA_POLICY_ALLOW_ALL=1，stdout 丢弃计时；机器 8 核，
他段并行 load 高，读数含争用，不外推。语料同 49557/49623：
64 字节/行全命中，MB = 1,000,000 字节。sagrep.rsa 未改
（883 行 md5 4a060abe 不变）；sagrep.sla 1034 -> 1183 行。

## 1. 阶段分解（32MB，500,000 行，修前探针 min of 3）

| 探针 | 秒 | 增量 |
|---|---|---|
| 读文件 | 0.429 | — |
| +整文 NUL contains | 0.568 | +0.139 |
| split 切行计数 | 0.627 | +0.198 |
| split+逐行 contains | 0.791 | +0.164 |
| 整文折叠 | 0.731 | +0.302 |
| 折叠+split+contains | 1.032 | — |
| plain -c 全形 | 0.919 | — |
| plain 输出全形 | 1.120 | — |

根因：读路径逐字节 Vec push 拷贝 + str_from_bytes_v 二次拷贝
（13.4ns/字节，最大单项）；折叠逐字节 push（9.4ns/字节）；
index_of 逐字节首字节扫描（4.3ns/字节）；split 先 collect
Vec<Str>（500k push + 第二趟迭代）；BufWriter append 逐字节
带 *pos 解引用。raw SLA 探针先行验证：u64 未对齐视图 load/
store 可用、str_from_bytes 是 runtime memcpy、FsReadBuffer
无 drop glue（free 为显式调用，旧 helper 从未调用）。

## 2. 修法（rust2asm 前端 lower.rs，分支 rust2asm-scan-49710）

提交 425b314174a7aaa6809f0bea58d02e4a3cf12989（基底
3059626，仅 lower.rs），已推 sarust 远端并 ls-remote 核头
一致。lib 测试 544/544（543 + 1 新；3 处 split 形状断言
随 streaming 形更新）。
- `rsa_fs_read_to_string` 零拷贝：返回 Str 直接视图 runtime
  读缓冲（旧形泄漏缓冲且拷贝，新形只泄漏不拷贝；32MB 读
  0.429 -> 0.159s，memcpy 路由 0.204s）。别名面同 split
  parts 既有口径，无 rsa 表面原地改 String 缓冲。
- `rsa_str_index_of` SWAR 首字节扫描：未对齐 &[u64] 视图
  haszero 掩码找候选词，候选词内逐字节验证，尾部逐字节；
  合同不变（首个 >= from 下标 / -1 / 空针钳制）。32MB 整文
  NUL miss 阶段 0.139 -> 约 0.017–0.040s。
- `rsa_str_ascii_lower`：str_from_bytes memcpy 一份 owned
  缓冲后 SWAR 原地折叠（掩码公式全字节值/位置穷举验证，
  尾字节逐字节）；接收者缓冲不被改。折叠阶段约
  0.302 -> 0.056s。
- `for part in s.split(sep)` 单/多 rune 臂 streaming 游标
  迭代，不再先 collect Vec<Str>；接收者/分隔符视图只绑
  一次（字段拷贝绑定，Str let 绑定是 move、会 UseAfterMove，
  探针实证），游标在 body 前推进，break/continue/return
  语义不变；空分隔符臂保持 per-rune collect。同 fn 多个
  split 循环合成名加序号消歧（Cx Cell 计数；旧 collect 形
  同名冲突为既有问题，本段一并修）。collect()/next() 形
  不变，仍走 collect helper。
- `rsa_buf_write` word-copy append：u64 词拷贝 + 尾字节，
  pos 本地化（尾字节经视图写，避 BorrowConflict，探针
  实证）。

修后 32MB 探针：读 0.159、+NUL 0.199、split 0.294、
split+contains 0.429、折叠 0.215、折叠+split+contains
0.502（load 约 6，min of 3）。

## 3. 验证

- 对拍五组（49623 套件换新二进制）：match15 15/15、
  recursive9 9/9、-i 13/15（2 既有 DIFF：i_binary 诊断
  通道、i_nonascii_café 非 ASCII 不折叠）、前缀 14/14
  （8+6）、--files 8/8；无 policy --files/-r 仍 rc2
  error 10。不回归。
- 边缘 36 格与 GNU grep 及修前基线逐字节 + rc 全等。
- SWAR 边界 573 格（模式偏移 0–20 x 模式长 1/2/3/7/8/9/
  16/17、NUL 位置 0–19、折叠边界字节、空模式/整行模式）：
  571 与 GNU 及基线全等；2 格空模式与基线全等、与 GNU
  不同（既有行为，未改）。
- streaming split 真跑：break/continue、空接收者、首尾
  分隔符、多 rune、嵌套 split 循环全对；body 内重绑接收者
  被前端 borrow 检查响亮拒绝（E0506 形，既有规则）。

## 4. 100MB（全命中语料，stdout 丢弃）

同轮三方 min of 5（load 7.3–8.5）：

| 形 | 新 | 基线（49623 形） | rg | 比值 |
|---|---|---|---|---|
| plain 输出 | 2.639 | 3.633 | 0.215 | 12.3x |
| -i 输出 | 3.428 | 5.148 | 0.366 | 9.4x |
| plain -c | 1.521 | 2.785 | 0.165 | 9.2x |
| -i -c | 1.575 | 3.579 | 0.267 | 5.9x |
| plain -n | 3.025 | 3.637 | 0.317 | 9.5x |

低 load 轮（约 5.2，min of 3）：plain 输出 2.28、-i 输出
3.18、plain -c 1.48–1.57、plain -n 2.48。对照 49623
读数：plain 输出 3.903 -> 2.28–2.64，-i 输出 6.139 ->
3.18–3.43，plain -n 3.782 -> 2.48–3.03。剩余大项：读
runtime 本体约 5ns/字节、逐行 contains 调用与 SWAR 设置
（约 270ns/行）、输出 append+write、-i 第二趟 split +
hit Vec。仍慢 rg 约一个数量级，未超越 rg。

## 5. 交卷刷新

- sarust `sagrep-rsa-submit-49267`（examples/sagrep-rsa）
  与 sala 同名分支（demos/grep-rsa）刷入新 sagrep.sla +
  本文件（sagrep.rsa 未改），PACKAGE-NOTE 增 refresh7 节。
  提交号与 ls-remote 核头见汇报。
- 本文件落 /media/vdb/ruili/sagrep-rsa/RESULT-49710.md；
  sagrep.sla 同步该目录。

## 6. 遗留登记（未擅自改）

- stdin read_to_string 仍逐字节 push 累积（无 bulk append
  表面；分块 Str + concat 是平方/对数拷贝，未立形待裁）。
- -i 单趟化需用户层切片表面（按偏移取原行），子集未立，
  登记待 muse 裁；现两趟 split + hit Vec 保留。
- 空模式与 GNU 不同（既有，基线一致），未改。
- 读缓冲零拷贝别名面：返回 String 与 runtime 读缓冲别名，
  缓冲永不释放（旧形亦然）；若将来立 String 原地变更表面，
  须回看此别名。登记。
- BufWriter 偏差面、push_str 本体、SLA fmt 整数、-i 非
  ASCII 不折叠、eprintln 诊断通道、sla_env_argc、空 argv
  丢弃、插件版 sa format 视图 CodegenError、read_dir 台账
  stage、Windows w05、sla 委托 PATH sa 校验：既有缺口未动。
