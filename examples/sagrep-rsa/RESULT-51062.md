# RESULT-51062 ruili 转 rsa 前端启动输出墙

段：muse 51062。基底：sarust 9c9725e8（50531 BufWriter word buffer + println piece 直写），
sci-work c0391a6（51008 lazy ino）。分支 rust2asm-startout-51062。
巡查工人两轮超时：探针定层与变体验证落盘 bench/（probe-v2..v6.log、make_variants*.py），
修法未应用。主会话接管收尾：按定层应用最小修法、验证、提交、RESULT、清缓存。

## 0. 构建口径

- 驱动：cargo 1.75.0 stable，rust2asm/ 下 `cargo test --lib --offline` /
  `cargo build --release --offline`，CARGO_TARGET_DIR=/media/vdb/ruili/51062/cargo-target。
- 全链：emit-sla → Rust CLI sla build-exe，cwd /root，
  SLA_STD_DIR=/media/vdb/sa_all/sla/sla_std，SA_STD_DIR 与 PATH 首位 sa 自建于
  sci-work（c0391a6），SLA_NO_FRESHNESS_CACHE=1，
  ZIG_GLOBAL_CACHE_DIR=/media/vdb/ruili/51062/zig-cache。
- 读数：同轮交替 A/B，min of 5（复测 min/med of 9），SA_POLICY_ALLOW_ALL=1，
  stdout/stderr 丢弃；load 随行标注。语料 bench/grid（gen.py：64B/行，
  high100 全命中、low100 万分之一命中、tree5000 = 50 目录×100 文件、每 10 文件 1 命中）。

## 1. 定层（bench 探针证据）

启动墙：BufWriter::new 急切分配。现行 rsa_buf_new() 在构造时 push 1024 个零 word
（8192B）。探针（5000 次迭代）：只构造+flush（p_bufnew）min 0.118–0.193s；
构造+写一行 56B+flush（p_bufsmall）0.184–0.199s；空进程/单 println 仅 ~0.004s。
懒分配变体 p_bufnew 降至 0.003–0.004s。sagrep 每文件建一个 BufWriter
（scan/scan_folded/单文件三处），小文件格（tree5000 plain/-c/-l 1.0–1.1s vs rg 0.2–0.4s）
与 --files/-c/-l 的逐文件 println 是主要受害面。

输出墙：println!/print! plain piece 逐 piece 直写 stdout（50531），一 piece 一次
sa_io_write_all。p_printc（5000×「name:count」三 piece）0.13–0.20s，
p_printname（5000×单 piece+换行，两次写）0.084–0.128s；
128B 语句 scratch 组装后一次写：0.016s 量级（v5 探针）。
strace c_tree：writev 20000 次（5000 文件×4 piece）。

变体取舍（v1–v7 探针）：bytes_buffer 后备（v1/v3）bulk 快（prefix 1.5→0.9s、
line 0.6→0.4s）但整数递归 append_byte 慢（bufn 1.2→1.7s）、小 writer 构造贵
（bufsmall 0.199→0.3s）、逐语句 alloc/free 贵（out 0.1→0.5s）；globals 池（v2）
逐 piece 全局 get/set 更慢且漏 flush；Vec 分级懒增长 + 语句 scratch（v4/v5/v6）
启动/小写/println 全胜、bulk 中性，为收敛形。v7 仅 cap 参数改形、构建失败未测。

## 2. 修法（仅 rust2asm/src/lower.rs，+289/-158）

A. BufWriter 分级懒增长：合成绑定 buf+pos → buf+pos+cap；构造只发
   `Vec::new()` + pos 0 + cap 0。helper 全加 cap 参数：rsa_buf_grow /
   rsa_buf_reserve(add)（need≤128→16 word、≤512→64、≤8192→1024；
   超限先 flush，piece 本身 >8192 才直写，与旧语义一致）；
   push_byte 按 cap 分级 grow、满 8192 才 flush。bulk copy 体不变。
   flush-only writer 永不分配。
B. println/print 语句 scratch 组装：hoist 对 plain piece 语句加内部
   out_begin!/out_end! 标记（scratch 名 __s05_view_N，piece 首参携带），
   lowering 发 rsa_out_begin（16 word）/ rsa_out_copy / rsa_out_copy_ln /
   rsa_out_i64/u64(+_ln) / rsa_out_flush。piece 超 128B：先 flush scratch
   再直写，字节与顺序不变；写粒度一语句一次。非 plain 形仍走 format! 路由。
不立新表面、不改语义；测试断言同步新发射形。

提交：8e19699（分支 rust2asm-startout-51062，基底 9c9725e）。
已推 box 本地 submit 树 /media/vdb/ruili/submit49267/sarust 并核头 8e19699；
GitHub ls-remote 无此分支，本机无 GitHub 凭证，请 muse 代推。

## 3. 验证

- lib：560/560 全过（首轮 559/560，1 失败为新测试 scratch 编号断言写错，
  按实际发射修正后全过；失败按名判定，非回归）。
- 单元探针 digest（新驱动发射 vs bench 记录基线 digest）：7/7 一致
  （bufprefix/bufline/bufn/bufnew/bufsmall/printc/printname，rc+字节数+md5）。
- sagrep base（9c9725e 发射）vs new 全链对拍矩阵 25/25 MATCH
  （stdout+stderr+rc 逐字节：usage/plain/-n/-c/-l/-i/空文件/缺失文件/
  stdin 三形/--files 树与空目录/-r plain/-c/-l/-n/low100 三格/high100 四格）。
- 无 SA_POLICY_ALLOW_ALL 时 --files base/new 同为 rc0 同输出（本环境口径，
  两版一致；门控语义未动）。

## 4. 读数（同轮 A/B，min of 5，load ~13–16）

单元探针 old→new：
- p_bufnew（5000×构造+flush）0.066→0.008s
- p_bufsmall（5000×构造+一行+flush）0.114→0.032s
- p_printc（5000×三 piece println）0.064→0.032s
- p_printname（5000×单 piece println）min 0.033→0.032s，med 0.065→0.033s
- p_bufline / p_bufprefix / p_bufn：首轮 min/med 互有高低，复测（min/med of 9，
  load ~10–15）bufline 0.164/0.165 vs 0.164/0.166、bufprefix 0.365/0.417 vs
  0.366/0.418，中性。

sagrep base→new（rg 同轮）：
- plain high100 1.054→0.969s（rg 0.218s，仍约 4.5x）；复测 0.874→0.867s 中性
- -c high100 首轮 0.415→0.518s，复测 0.416/0.518 vs 0.415/0.466，中性
- -l high100 0.515→0.519s（rg 0.005s，早退语义不同，不可比）
- --files tree5000 min 0.065→0.064s，med 0.116→0.067s（rg 0.016s）
- -r -c tree5000 0.215→0.165s（-23%）
- -r plain tree5000 0.215→0.165s（-23%）
- usage 无参 0.008→0.004s
仍慢于 rg，未超越；sala demos 拷贝条件未达成。

## 5. 遗留

- bulk 输出 bytes_buffer 后备（v3 prefix/line 快约 1.5x）未采：整数/小写/逐语句
  三面更慢；若后续立段，需整数批量渲染 + 小 writer 廉价构造一并解决。
- println scratch 每语句 alloc 16 word；全局复用 scratch 被 v1/v2 探针否定
  （崩溃/全局 get-set 贵），未再试。
- 既有遗留不变：空 argv 丢弃、eprintln 通道、非 ASCII -i 折叠、
  sla build-exe PATH sa 校验、read_dir 台账（dot）、Windows w05、
  融合界扩否、别名洞。
- 交卷分支（sagrep-rsa-submit-49267 两仓）未刷新：本段只交驱动分支，
  是否 refresh 请 muse 裁。
- GitHub 代推待 muse（见 §2）。

## 6. 清理

段首清探针二进制/.o/.sa/.sa_cache 与 sci-work .zig-cache/.probe_tmp
（磁盘 16G→18G 可用）；段末清自有 cargo-target/cargo-home/zig-cache/探针与 sagrep
二进制及 .o/.sa_cache 与 grid 语料（gen.py 可再生），保留源码、
bench 证据（.sla/.rsa/.log/脚本）、RESULT。段末 df 见汇报。
