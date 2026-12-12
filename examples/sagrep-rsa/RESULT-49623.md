# RESULT — muse 49623 段 (2026-12-12)

派段原文：「ruili下一段rsa批量输出表面。」
结论先行：**批量输出表面已立**。原生 Rust 形
`let mut out = std::io::BufWriter::new(std::io::stdout());`
+ `write!(out, ..)` / `writeln!(out, ..)` + `out.flush()`
（`use std::io::Write;` 放行校验），rust2asm 前端降级到
`rsa_buf_*` helper：预分配 8192 字节 `Vec<u8>`（原生
BufWriter 默认容量）+ 位置，下标赋值 append，一块一次
`sa_io_write_all(sa_io_stdout(), ..)`。sagrep 三处输出
（scan / scan_folded 匹配行、list_dir --files）改走
writer，字节/顺序不变。100MB plain 输出 8.356s ->
3.903s、-i 输出 9.605s -> 6.139s（同轮基线二进制
7.853s / 9.604s，rg 0.220s / 0.368s，比值 17.7x /
16.7x）；-n 输出 3.782s（基线同轮 46.017s，rg 0.368s，
10.3x）。仍慢于 rg，未超越。
证据口径：盘上产物、提交号、ls-remote 核头、全链真跑
读数。构建链同 49557：rust2asm（本段分支
rust2asm-batch-output-49623 3059626，基底
rust2asm-perf-49557 f33845d3）--emit-sla -> Rust CLI sla
build-exe（cwd /root、SLA_STD_DIR=
/media/vdb/sa_all/sla/sla_std、SA_STD_DIR 与 PATH 首位
sa 均为 sci read-dir-gate-49416 ac1fac1 独立 worktree 的
Debug 自建；无 policy --files/-r rc2 error 10 校验门控
在位）。运行口径 SA_POLICY_ALLOW_ALL=1，stdout 丢弃
计时；机器 8 核、load average 约 5.9–7.9（他段并行），
读数含争用，不外推。语料同 49557：64 字节/行全命中，
MB = 1,000,000 字节。sagrep.rsa 863 -> 883 行 md5
4a060abee6306ae481512cb081382e00；sagrep.sla 934 ->
1034 行 md5 c1b02e8d9673bce095d859438d92f036。

## 1. 根因探针（32MB，500,000 行，现有表面）

| 探针 | 秒 |
|---|---|
| 逐行 println! | 2.19–2.55 |
| 逐行 format!("{}\n", line) 丢弃 | 1.02–1.22 |
| 逐行 format!("{}:{}", i64, line) 丢弃 | 8.46 |
| 逐行 format!("{}:{}", "name", line) 丢弃 | 0.89 |
| push_str 累积 8 行/块 + print! | 2.70 |
| push_str 累积 32 行/块 + print! | 7.30 |
| push_str 累积 256 行/块 + print! | 49.31 |
| raw SLA Vec<u8> push/pop 缓冲 | 1.59 |
| raw SLA 逐行 sa_io_write_all | 1.60 |
| raw SLA 预分配 Vec + 下标赋值缓冲 | 0.94 |

读法：`println!` 降级为 `println("{}", format!(..))`
双重 format + 逐行 write；已有 `push_str` 降级为
`format!("{}{}", s, x)` / `str_concat`，每次新分配
owned buffer 并全量拷贝累积串，批量累积是平方项，
不能作批量输出面；SLA fmt 的整数格式化约 14us/次
（format 整数探针 8.46s vs 双串 0.89s），是 -n/前缀形
即使缓冲也慢的根因（修前 -n 100MB 29–46s）。Vec 按值
传参的 move-return 缓冲形 53.94s（深拷贝），&Vec
push/pop 形 1.59s，预分配 + 下标赋值形 0.94s 最快，
定形取后者。writer 创建（8192 预分配）约 0.075ms/个
（2000 个 0.15s）。

## 2. 立形（rust2asm 前端，分支 rust2asm-batch-output-49623）

提交 3059626728a96b40d5600cf346a4481924473e5e（基底
f33845d3，lower.rs +669/-47、parser.rs +3/-3），已推
sarust 远端并 ls-remote 核头一致。lib 测试 543/543
（538 + 5 新）。
- parser：write!/writeln! 入 builtin 形名单（同
  print!/println! 先例，muse 32350(a) 族）。
- `use std::io::Write;` 校验放行（原生 writeln/flush
  需 trait 在作用域）；其余 std import 仍响亮拒绝。
- writer 绑定 desugar 为两个合成绑定（split iterator
  先例）：`__bw_<name>_buf: Vec<u8> = rsa_buf_new()` +
  `__bw_<name>_pos: i64 = 0`；helper rsa_buf_new /
  rsa_buf_write / rsa_buf_flush / rsa_buf_push_byte /
  rsa_buf_write_i64 / rsa_buf_write_u64 一次发射。
  单次写超缓冲：先 flush 再直写 span。
- write!/writeln! 平 `{}` 洞分片 append：字面片、
  串局部视图直 append（plain 行零拷贝）、整数局部/
  字面/cast 由 rsa_buf_write_i64/u64 直写缓冲（i64::MIN
  真跑 -9223372036854775808 正确）；非平 spec（{:?}/
  宽度/进制）与不可证形状回退 format! temp 路由，
  语义不依赖优化。writeln!(out) 无参写换行。
- 命名偏差（登记在 BUFWRITER_HELPER 文档）：仅 stdout
  sink；仅同 fn `let mut` 局部（传参/返回/存储/重绑
  响亮拒绝）；无 drop-flush，须显式 .flush()；
  write!/writeln!/.flush() 返回 () 而非 io::Result<()>
  （写错误不外露，同 println 路径 sa_print_bytes 口径）。
  with_capacity、非 stdout sink、.write_all()、值位
  write!/flush 均响亮拒绝并指明支持形。
- 附带：collect_local_strs 记录 split 循环变量为 Str
  （lower_for 本已如此），使 plain 行分片可证。

## 3. sagrep 改动

scan / scan_folded 匹配行 println! -> writeln!(out, ..)，
函数返回前 flush（count/list/binary 早返回路径不建
writer 的 scan_folded；scan 无条件建 writer、循环后
flush 再印 count/list/binary，空 flush 无输出）；
list_dir --files 同改，递归前 flush 保 readdir 顺序。
-c/-l/诊断/usage 不变。

## 4. 验证

- 对拍五组（49557 套件换新二进制）：match15 15/15、
  recursive9 9/9、-i 13/15（2 既有 DIFF：i_binary
  诊断通道、i_nonascii_café 非 ASCII 不折叠）、前缀
  14/14、--files 8/8 + 不存在 rc2；无 policy
  --files/-r 仍 rc2 error 10。不回归。
- 边缘 36 格（空/单行/无尾换行 x2/20000 字节超长行/
  5000 行/CRLF/仅换行/长前缀 x plain/-n/-i/-c）：
  与 GNU grep 及修前基线二进制逐字节 + rc 全等。
- writer 边缘真跑：空 flush、writeln!(out)、write!
  无换行、格式参数、5000 行跨块、flush 后再写、
  位置/字面花括号、负数/零/u32max/i64::MIN 渲染。

## 5. 100MB（全命中语料，stdout 丢弃）

同轮三方（load 5.86–7.08）：

| 形 | 新 | 基线（49557 形） | rg | 比值 |
|---|---|---|---|---|
| plain 输出 | 3.903 | 7.853 | 0.220 | 17.7x |
| -i 输出 | 6.139 | 9.604 | 0.368 | 16.7x |
| plain -n | 3.782 | 46.017 | 0.368 | 10.3x |
| 前缀（同文件 x2，200MB 输出） | 8.567 | 16.760 | 0.824 | 10.4x |

另一轮（load 7.62–8.00）：plain 3.894（基线 7.910，
rg 0.267，14.6x）、-i 5.301（基线 10.083，rg 0.569，
9.3x）、plain -c 2.827（基线 2.948，rg 0.215）、
-i -c 3.835（基线 3.694，rg 0.316）——-c 形不受影响
（差在争用噪声内）。对照 49557 读数：plain 输出
8.356 -> 3.903，-i 输出 9.605 -> 5.301–6.139。输出形
与 -c 形差距基本抹平（plain 输出 3.903 vs -c 2.827，
剩余为 append 字节拷贝 + flush write）。仍慢 rg 一个
数量级，未超越 rg。

## 6. 交卷刷新

- sarust `sagrep-rsa-submit-49267`（examples/sagrep-rsa）
  与 sala 同名分支（demos/grep-rsa）刷入新 sagrep.rsa /
  sagrep.sla + 本文件，PACKAGE-NOTE 增 refresh6 节。
  提交号与 ls-remote 核头见汇报。
- 本文件落 /media/vdb/ruili/sagrep-rsa/RESULT-49623.md；
  sagrep.rsa/.sla 同步该目录。

## 7. 遗留登记（未擅自改）

- BufWriter 偏差面：drop-flush、io::Result 返回、
  with_capacity、非 stdout sink、writer 传参/返回/
  存储、.write_all()/.as_bytes() 均未立，待 muse 裁
  是否扩面。write!/writeln! 是 print 族新特殊形，
  按 32530 登记于此（基础语法未变，原生 Rust 形）。
- push_str 本体仍是 format/concat 全量拷贝形，累积
  用法平方；本段以 BufWriter 绕开，未修 push_str
  （表示层无容量字段，摊还需改 String 表示，待裁）。
- SLA fmt 整数格式化约 14us/次本体未动；println!/
  format! 整数形仍吃此成本（-c 计数打印等单次无碍）。
- u64::MAX 字面量 SLA 不可解析、大 i64 字面量 arith
  截断：既有限制，本段探针复现，未动。
- -i 非 ASCII 不折叠、eprintln 诊断通道、sla_env_argc、
  空 argv 丢弃、插件版 sa format 视图 CodegenError、
  read_dir 台账 stage、Windows w05、sla 委托 PATH sa
  的校验：既有缺口未动。
