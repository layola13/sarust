# RESULT — muse 50061 段 (2026-12-12)

派段原文：「ruili下一段-i折叠输出面。」
结论先行：**-i 折叠/输出面根修落地，最大单项不是折叠而是
逐行 helper 调用数**。100MB 全命中（同轮三方轮转、min of 5、
load 7.4 -> 11.8，他段并行争用，读数含争用不外推）：
plain 输出 1.270s（基线 2.092，rg 0.217，5.9x）、
-i 输出 1.831s（基线 3.202，rg 0.368，5.0x）、
plain -c 0.868s（基线 0.870，rg 0.165，5.3x）、
-i -c 1.069s（基线 1.070，rg 0.365，2.9x）、
plain -n 1.930s（基线 2.580，rg 0.316，6.1x）。
plain 输出 -39%、-i 输出 -43%、plain -n -25%；-c 两格与基线
持平（本段修法不在 -c 路径上，如实记）。仍慢于 rg，未超越；
sala demos 拷贝条件未达成。
另发现并修复 49926 融合扫描的无命中平方级缺陷（见 §2.4）：
100MB 无命中 plain -c 基线 >180s 超时，新版 0.919s
（rg 0.066）；-i 无命中 -c 1.523s（rg 0.115）。
证据口径：盘上产物、提交号、ls-remote 核头、全链真跑读数。
构建链同 49926：rust2asm（本段分支
rust2asm-i-fold-output-50061 34e784d，基底
rust2asm-fused-split-contains-49926 d23dea9）--emit-sla ->
Rust CLI sla build-exe（cwd /root、SLA_STD_DIR=
/media/vdb/sa_all/sla/sla_std、SA_STD_DIR 与 PATH 首位 sa
均为 sci read-dir-gate-49416 ac1fac1 独立 worktree 的 Debug
自建；无 policy --files/-r rc2 error 10 校验门控在位）。
运行口径 SA_POLICY_ALLOW_ALL=1，stdout 丢弃计时；语料同
49557 起：64 字节/行全命中，MB = 1,000,000 字节。
sagrep.rsa 860 -> 864 行（-c/-l 跳过 binary 全文扫描）；
sagrep.sla 1611 -> 1631 行（ln helper 三形）。

## 1. 成本分解（探针，动手前）

基线同轮 min of 5（load ~14）：plain -c 0.985、-i -c 1.272、
plain 输出 2.628、-i 输出 3.682。拆账：
- 折叠（整文 memcpy + SWAR fold + 分配）：-i -c 与 plain -c
  差 ~0.29s，是 -i 独有项里最小的一项。
- 输出增量：plain 输出比 plain -c 多 1.64s；-i 输出比
  -i -c 多 2.41s，-i 输出增量比 plain 多 ~0.77s。
- 发射核查定位逐行调用数：plain 每命中行 3 次
  rsa_buf_write（行、"\n"、空串哨兵）；-i 每命中行再加
  2 次 rsa_str_slice（__ib_guard 重复求值 + oline 本体）。
- SLA 层变体探针（轮转 min of 5，load 9.4）：去 guard
  -i 输出 2.739 -> 2.578（-0.16）；再去空串哨兵
  -> 2.077（-0.50）；plain 输出去哨兵 2.077 -> 1.639
  （-0.44）。即每多一次逐行 helper 调用约 0.16-0.5s/
  1.56M 行。64K 缓冲（8192 -> 65536）探针无收益
  （2.087 vs 2.077），不采。
裁决：最小根修 = 消逐行多余调用（哨兵、newline 独立
append、guard 重复切片），不改折叠算法、不扩子集表面。

## 2. 修法（全在 rust2asm/src/lower.rs，+186/-30，另 sagrep.rsa 4 行）

1. writeln! 换行折进最后一片：bufwriter_pieces 把末片
   write_str/write_int/write_uint 改 writeln_str/
   writeln_int/writeln_uint，降低为单次 rsa_buf_write_ln /
   rsa_buf_write_i64_ln / rsa_buf_write_u64_ln（值+换行
   一次调用；大行 >8192 直写值+换行字节，语义同前）。
   write! 不变；writeln!(out) 仍单次 ln("")。
2. 去空串哨兵：hoist 把最后一片作为语句本体，不再留
   write_str("") 占位（仅空 format 的 write! 保留哨兵）。
3. Range 切片去 guard：&s[lo..hi] 降低为已检查的
   rsa_str_slice（bounds + 字符边界 panic 32，49831），
   __ib_guard 重复求值在三处创建点（临时借用/let 借用/
   rebind）统一跳过；普通 &v[i] guard 不变。Vec range
   切片仍响亮拒绝。
4. 融合 hit 扫描 bound（分解时发现）：49926 融合扫描
   字循环 `while hwi < words && hit == 0` 未按行尾 bound，
   无命中行逐行重扫到 EOF（平方级，100MB 无命中
   >180s 超时）；字节循环本已被 hiend cap，无假命中，
   纯性能缺陷。改为 `hwi * 8 <= hlast`，命中结果不变。
5. sagrep.rsa：binary 全文扫描仅输出模式需要，-c/-l
   短路跳过（scan/scan_folded 两处）。-c 读数与基线持平，
   收益在噪声内，如实记，不夸大。

## 3. 验证

- lib 557/557（555 + 2 新测：writeln 折换行/无哨兵、
  range 切片无 guard；2 既有测断言更新为 ln 形）。
- 全链探针（probe50061.rsa）：writeln int/u64/空、
  write! 无换行拼接、切片借用输出全合预期 rc0；
  切片 OOB 仍 PANIC code=32 rc101（guard 去除不丢检查）。
- 对拍五组不回归：match15 15/15、recursive9 9/9、
  -i 13/15（既有 2 DIFF：i_binary 通道、i_nonascii_café）、
  prefix 14/14（8+6）、--files 8/8、无 policy rc2 error 10。
- stdin 专项 18/18 vs 基线（16/18 vs GNU，2 既有 binary
  通道 DIFF）。
- 边缘 105 格：105/105 vs 基线；97/105 vs GNU，8 DIFF
  均既有（binary 通道 5、空 argv 丢弃 3）。含 >8K/64K
  长行，ln 大行直写路径在覆盖内。
- 发射核查：sagrep.sla __ib_guard 0 处、命中行单次
  rsa_buf_write_ln、融合字循环带 hlast bound。

## 4. 偏差 / 遗留登记（待裁）

- 折叠本身（~0.29s/100MB：memcpy + SWAR 两趟）未动：
  无未初始化分配表面可把拷贝与折叠融合为一趟；
  是否立新表面待裁。-i 输出仍比 plain 输出多 0.56s
  （折叠 0.29 + 原行冷读/切片余量）。
- 输出剩余成本：每命中行仍 1 次 rsa_buf_write_ln 调用
  + 逐字拷贝循环；内联 append（同融合 contains 形）
  可能再省一档，属新发射形，待裁是否立段。
- -c 两格未改善：plain -c 5.3x rg、-i -c 2.9x rg；
  扫描面（split memchr + contains + 折叠）是下一成本项。
- 无命中 -i -c 1.523s 明显高于命中 1.069s（首字节
  候选逐行验证失败 + 折叠），登记未深挖。
- 既有遗留不变：融合界、别名洞、空字符串 argv 丢弃、
  binary 诊断通道、非 ASCII 不折叠、sla build-exe PATH
  sa 校验、read_dir 台账 stage、Windows w05。
- 仍慢于 rg（plain 5.9x、-i 5.0x、-c 5.3x/2.9x）；
  超越 rg 后入 sala demos + 六端对照条件未达成。

## 5. 复现

段树 /media/vdb/ruili/50061（sarust 分支
rust2asm-i-fold-output-50061 34e784d 已推远端 ls-remote
核头；sci-work 为 read-dir-gate-49416 ac1fac1 拷贝）。
驱动：cargo build/test --offline（stable 1.75.0，
HOME/CARGO_HOME 在段树下，target-dir 段树下；注意
cargo test 不刷新 bin，构建 sagrep 前先 cargo build）。
sagrep：bash build.sh sagrep.rsa sagrep50061（emit-sla ->
sla build-exe，口径见首段）。分解 decomp.py / probe50061.py
（SLA 变体探针）；对拍 test49885.py、teststdin49885.py、
edge105.py；读数 bench50061.py（100MB 轮转 min of 5，
new/base/rg 同轮，无命中仅 new/rg）。语料 gen.py
64 字节/行全命中。段末清自有 cargo-target/sci-work/
语料/二进制。
