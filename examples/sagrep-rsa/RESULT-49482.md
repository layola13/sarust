# RESULT — muse 49482 裁定段 (2026-12-12)

裁定原文：「ruili遗留裁定正式八格复跑开段前缀隐藏文件按GNU修。」
处置：-r 默认操作数 `./` 前缀按 GNU 修；--files 隐藏文件按
rg --files 修（跳过）；正式八格复跑（自建 bench，口径见 §3，
verify.py 本体未在盘上找到）。无新前端表面：starts_with /
strip_prefix / 切片实测均不在子集内（响亮拒绝），修法只用
既有 split/contains/format 形。
证据口径：盘上产物、提交号、ls-remote 核头、全链真跑读数。
构建链：rust2asm（sarust rust2asm-ascii-lower-49416
e960ef3f80aa2f7fbc6f15c52101e1d8a82ec5c6，stable cargo build）
--emit-sla -> Rust CLI sla build-exe（cwd /root、产物
/root/sagrep49482，SLA_STD_DIR=/media/vdb/sa_all/sla/sla_std，
SA_STD_DIR=/media/vdb/ruili/49482/sci-work/sa_std，
PATH 首位 /media/vdb/ruili/49482/sci-work/zig-out/bin；
sci-work 为 read-dir-gate-49416
ac1fac191b6723c95d03ab070febf921e97edffa 的独立 worktree，
zig build -Doptimize=Debug 自建门控 sa）。注意：sla 委托
PATH 上的 sa，libsa_std 随 sa 所在树；误用 sci-tls-gate 的
sa 时 read_dir 门控不生效（实测无 policy --files rc0），
换门控 sa 后无 policy --files/-r 均 rc2 error 10。运行口径
SA_POLICY_ALLOW_ALL=1（stderr 有 audit trace），对拍比
stdout 逐字节 + rc。
程序：sagrep.rsa 863 行 md5 8dd3c8dc3d944120662a467126fe8085
（755 -> 863）；sagrep.sla 891 行 md5
37c80847f1f5025244da213196c3fc37。

## 1. 前缀修（-r 按 GNU grep 3.11）

先实测 GNU 口径：-r 无操作数输出无前缀（a.txt、sub/b.txt、
.hidden、.hdir/c.txt）；显式 `.`/`./` 保留 `./` 前缀；
`./tree` 保留；`tree/`、`tree//`、`tree///` 均归一为
tree/a.txt；`.//` 归一为 ./a.txt；内嵌双斜杠 tree//sub
保留 tree//sub/b.txt。
修法（sagrep.rsa 层）：
- main 区分默认操作数与显式操作数（default_operand 旗标
  线程化 scan_operand_one -> scan_operand）；仅默认时对
  第一层 entry 路径去一个前导 `./`（split("./") 重拼，
  内嵌 `./` 如目录名 `x.` 原样保留）；剥后的目录路径使
  深层 entry 天然无前缀。显式 `.` 不剥，与 GNU 一致。
- entry 路径先折叠末段前斜杠串为单斜杠
  （collapse_last_slash_run，split("/") 两遍）：修
  htree//、htree///、.// 的尾斜杠归一，内嵌 // 不动。
  --files 不折叠：rg --files htree// 保留 htree//a.txt，
  sagrep 原样一致（对拍 MATCH）。

## 2. 隐藏修（--files 按 rg 14.1.0，-r 保持 GNU）

先实测 rg 口径：--files 跳过隐藏文件且不进隐藏目录；
显式隐藏根（.hroot、tree/.hdir）仍列其非隐藏内容；
--files . 保留 ./ 前缀且跳隐藏；全隐藏目录 rc1 无输出。
修法：list_dir 对每个 entry 以 file_name() 判隐藏
（split(".") 首段为空的既有惯用法），隐藏文件与隐藏目录
一并跳过；根操作数不判隐藏。-r 不改，隐藏照常包含
（GNU 对拍含 .hidden/.hdir 用例 MATCH）。

## 3. 对拍（stdout 逐字节 + rc，allow-all）

- 原 match15：15/15 MATCH（不回归）。
- 递归 9：9/9 MATCH（不回归）。
- -i 15：13/15 MATCH；2 DIFF 为 49416 既有登记
  （i_binary 诊断通道、i_nonascii_café 非 ASCII 不折叠），
  本段未动。
- 前缀专项 14/14 MATCH（对 GNU）：无操作数
  plain/-n/-l/-c/无命中 rc1、显式 ././、./sub、htree、
  ./htree、htree/、htree//、htree///、.//、htree//sub、
  隐藏根递归、全隐藏目录递归。
- --files 专项 9/9 MATCH（对 rg，排序后行集 + rc，rg
  输出序并行不定）：htree、./htree、htree/、htree//、
  cwd 内 .、隐藏根 .hroot、隐藏子目录根、全隐藏 rc1、
  空目录 rc1。--files 不存在路径 rc2（诊断走 stdout，
  eprintln 既有缺口）。
- 门控不回归：无 policy --files htree rc2 error 10；
  无 policy -r 无操作数 rc2 `sagrep: .: error 10`；
  无 policy -r htree rc2 error 10。

## 4. 正式八格复跑（自建 bench49482.py，单跑 timeout 30s）

verify.py 本体未找到，按 RESULT-49029 §八格口径自建并
在此注明语料定义：100MB = 100,000,000 字节、64 字节/行、
1,562,500 行；低命中 156 行含 needle，高命中全行含
needle，-c 与 -i（pattern NEEDLE）用高命中文件；5000
小文件 = 50 目录 x 100 文件、每文件 20 行、每 10 个
文件 1 行命中（共 500 命中行）；递归格 = 该树 -r plain，
5000 小文件格 = 该树 -r -c；-l 格 = sci src 递归
-l policyAllows（rg 命中 29 文件）；--files 格 = 5000 树。
对照 rg 14.1.0，同机单跑，stdout 丢弃，sagrep 带
SA_POLICY_ALLOW_ALL=1。机器 8 核、跑时 load average
约 10.3-11.7（他段并行构建/bench 在跑），读数含争用，
不外推。

| 格 | sagrep | rg | 比值 sagrep/rg | rc |
|---|---|---|---|---|
| 1 低命中 100MB | 23.382s | 0.067s | 347.83x | 0/0 |
| 2 高命中 100MB | 22.401s | 0.268s | 83.54x | 0/0 |
| 3 -c 100MB | 16.583s | 0.272s | 61.04x | 0/0 |
| 4 -i 100MB | timeout 30s | 0.520s | 不成立 | timeout/0 |
| 5 递归 5000 树 | 19.749s | 0.677s | 29.18x | 0/0 |
| 6 5000 小文件 -c | 23.254s | 0.068s | 343.35x | 0/0 |
| 7 -l sci src | 2.697s | 0.173s | 15.62x | 0/0 |
| 8 --files 5000 | 2.351s | 0.034s | 69.92x | 0/0 |

7/8 格在 30s 内完成；-i 格 30s 超时如实登记（49416
读数 10MB -i plain 2.86s，线性外推 100MB 约 29s，
本跑 load 争用下越界；未复跑凑数）。与 rg 差距仍为
1-2 个数量级，未超越 rg，不宣称八格通过。

## 5. 交卷刷新

- sarust `sagrep-rsa-submit-49267`（examples/sagrep-rsa）
  与 sala 同名分支（demos/grep-rsa）刷入新 sagrep.rsa/.sla
  + 本文件，PACKAGE-NOTE 增 refresh4 节；提交号与
  ls-remote 核头见汇报。
- 本文件落 /media/vdb/ruili/sagrep-rsa/RESULT-49482.md；
  sagrep.rsa/.sla 同步该目录。

## 6. 遗留缺口（登记，未擅自改）

- -i 100MB 格 30s 超时（见 §4）；性能仍慢 rg 1-2 数量级。
- -i 非 ASCII 不折叠、eprintln 诊断通道、sla_env_argc
  符号、空 argv 丢弃、插件版 sa format 视图
  CodegenError：既有缺口未动。
- --files 无操作数形未立（rg --files 默认 cwd；本程序
  仍要求 DIR 操作数，未在裁定内）。
- read_dir 台账 stage、Windows w05 同名入口门控：待裁/待查
  （49416 §1/§4 原样）。
- 构建口径坑（新登记）：sla build-exe 委托 PATH 上的 sa，
  libsa_std 随 sa 所在树而非 SA_STD_DIR；用错 sa 会静默
  丢 read_dir 门控（见首段）。是否立校验待 muse 裁。
