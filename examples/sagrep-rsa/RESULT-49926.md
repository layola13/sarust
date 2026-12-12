# RESULT — muse 49926 段 (2026-12-12)

派段原文：「ruili立融合split contains原生形。」
结论先行：**融合 split+contains 原生形落地**，载体为新立的
`split_terminator(sep)` streaming 形；sagrep 两处热循环
（scan / scan_folded）改用 `split_terminator("\n")` 后
`line.contains(pattern)` 融合为 hoisted-needle 内联扫描，
无逐行 helper 调用。100MB 全命中（同轮三方、min of 5、
load 10.4 -> 11.5，他段并行争用大，读数含争用不外推）：
plain 输出 2.125s（基线 3.146，rg 0.266，8.0x）、
-i 输出 3.488s（基线 3.538，rg 0.616，5.7x）、
plain -c 0.970s（基线 1.891，rg 0.321，3.0x）、
-i -c 1.426s（基线 2.053，rg 0.467，3.1x）、
plain -n 2.830s（基线 3.281，rg 0.367，7.7x）。
plain -32%、plain -c -49%、-i -c -31%、plain -n -14%；
-i 输出仅 -1%（整文折叠 + 输出主导，融合收益被掩盖，
如实记）。仍慢于 rg，未超越；sala demos 拷贝条件未达成。
证据口径：盘上产物、提交号、ls-remote 核头、全链真跑读数。
构建链同 49885：rust2asm（本段分支
rust2asm-fused-split-contains-49926 d23dea9，基底
rust2asm-memchr-49885 e98f083）--emit-sla -> Rust CLI
sla build-exe（cwd /root、SLA_STD_DIR=
/media/vdb/sa_all/sla/sla_std、SA_STD_DIR 与 PATH 首位 sa
均为 sci read-dir-gate-49416 ac1fac1 独立 worktree 的 Debug
自建；无 policy --files/-r rc2 error 10 校验门控在位）。
运行口径 SA_POLICY_ALLOW_ALL=1，stdout 丢弃计时；语料同
49557 起：64 字节/行全命中，MB = 1,000,000 字节。
sagrep.rsa 858 -> 860 行（两处 split 改 split_terminator
+ 注释）；sagrep.sla 1494 -> 1611 行（terminator 游标 +
融合 hit 扫描发射）。

## 1. 定形（muse 49926 登记立项）

载体取 `split_terminator(sep)`，不取 `lines()`：lines 剥尾
`\r` 会新增 CRLF DIFF；split_terminator 保留 `\r`、仅不产
尾空片（对非空 pattern 永不命中），sagrep 无语义变化改用。
表面（v1，全在 rust2asm/src/lower.rs，+902/-46）：
- `for part in s.split_terminator(sep)` streaming：空分隔符
  走 terminator collect helper + Vec 循环；单/多符走游标
  循环 `while start < src.len`，part 绑
  `str_slice(src, pstart, pend)`。单字节字面分隔符复用
  49885 hoisted 内联 memchr；多符走 `rsa_str_index_of`。
- `.collect()` 与 `let it = ...; it.next()`：terminator
  collect helper 三形（single/multi/empty）。空分隔符
  terminator 语义：首空片 + 逐 rune、无尾空片
  （"ab" -> ["","a","b"]，"" -> [""]）。
- 裸值形响亮拒绝（同 split）。

融合（仅 terminator 循环 + 单字节字面分隔符）：
- 循环体 AST 预扫描收集 `part.contains(needle)` 的不同
  needle（字面量或 `&str` 局部）与全部被重绑/赋值/变异
  的名字。needle 须循环不变、循环变量与接收者局部未被
  触碰，否则不融合（contains 保持 `rsa_str_contains`
  helper，同语义，仅逐行设置保留——登记偏差界）。
- 每 needle 在循环外 hoist：ndl 视图、nview、首字节、
  broadcast；逐 part 在 `[pstart, pend)` 上内联 SWAR
  首字节扫描 + 逐字节验剩余，算 hit 0/1；contains 点
  降低为 `(hit == 1)`。空 needle hit=1；needle 长于
  part hit=0；1 字节 needle 同形（验字节循环为空）。
- 嵌套同名变量：最内层上下文决定，遮蔽不穿透外层。

## 2. 验证

- lib 555/555（547 + 8 新测：融合发射、字面 needle、
  回退、多符不融合、collect 三形、iterator、裸值拒绝）。
- 全链探针（probe49926.rsa）：collect 尾分隔符/空接收者/
  空分隔符/多符、streaming 计数（尾换行/无尾/空/仅换行）、
  融合空 needle/超长/跨分隔符/首尾命中/1 字节、iterator
  三步，全部合 Rust 语义预期，rc0。
- 对拍五组不回归：match15 15/15、recursive9 9/9、
  -i 13/15（既有 2 DIFF：i_binary 通道、i_nonascii_café）、
  prefix 14/14（8+6）、--files 8/8、无 policy rc2 error 10。
- stdin 专项 18/18 vs 基线（16/18 vs GNU，2 既有 binary
  通道 DIFF）。
- 边缘 105 格（本段重建脚本 edge105.py：15 内容 x 4 形 +
  10 pattern x 3 形 + 15 stdin）：105/105 vs 基线；
  97/105 vs GNU，8 DIFF 均既有（binary 通道 5、空 argv
  丢弃 3）。
- 发射核查：sagrep.sla 两处 hit 绑定 + `(hit == 1)`，
  无 `rsa_str_contains(line/fline` 逐行调用。

## 3. 偏差 / 遗留登记（待裁）

- 融合界：仅单字节字面分隔符 + 循环不变 needle（字面量
  或未触碰的 `&str` 局部）。多符分隔符、被重绑 needle、
  String needle（`&pat` 形）等不融合，走 helper 同语义。
  是否扩界待裁。
- 别名洞（登记）：循环体变异另一别名 needle 缓冲的
  String 无法证明不变，与既有 split view 生命周期缺口
  同类。
- -i 输出收益被整文折叠 + 输出掩盖；折叠/输出面是
  下一成本项（未立段）。
- 既有遗留不变：空字符串 argv 丢弃、binary 诊断通道、
  非 ASCII 不折叠、sla build-exe PATH sa 校验、
  read_dir 台账 stage、Windows w05。
- 仍慢于 rg（plain 8.0x、-c 3.0x）；超越 rg 后入 sala
  demos + 六端对照条件未达成。

## 4. 复现

段树 /media/vdb/ruili/49926（sarust 分支
rust2asm-fused-split-contains-49926 d23dea9 已推远端
ls-remote 核头；sci-work 为 read-dir-gate-49416 ac1fac1
拷贝）。驱动：cargo build/test --offline（stable 1.75.0，
HOME/CARGO_HOME 在段树下，target-dir 段树下）。
sagrep：bash build.sh sagrep.rsa sagrep49926（emit-sla ->
sla build-exe，口径见首段）。对拍 test49885.py、
teststdin49885.py、edge105.py；读数 bench49926.py
（100MB min of 5，new/base/rg 同轮）。语料 gen.py
64 字节/行全命中。段末清自有 cargo-target/sci-work/
语料/二进制。
