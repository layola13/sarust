# RESULT — muse 49323 裁定段 (2026-12-12)

四项：驱动分支推远端 / 刷新两交卷分支 / read_dir 立项 / 平方级性能优化。
证据口径：盘上产物、提交号、ls-remote 核头、全链真跑读数（SA_POLICY_ALLOW_ALL=1，
Rust CLI sla build-exe，cwd /root、产物 /root，避免 sa_std 祖先解析命中陈旧树）。

## 1. 驱动分支推远端

- `rust2asm-argv-fs-stdin` 推 sarust 远端，ls-remote 核头
  `d4f72c89c7f15b487de69ec12dc249177153ad04`（推送前远端无此分支）。

## 2. 刷新两交卷分支（第一轮，IO 版）

- sarust `sagrep-rsa-submit-49267`：`db4baf0 -> c74f4f4e0eb186a09791d0e9476b9fb2738eb07a`
  （examples/sagrep-rsa），ls-remote 核头一致。
- sala `sagrep-rsa-submit-49267`：`8e81eaa -> 8877735a29ed7767cfd4521ba7b7bb44972b464d`
  （demos/grep-rsa），ls-remote 核头一致。
- 内容：sagrep.rsa（390 行，md5 7a94687b…）/ sagrep.sla / RESULT-49029.md
  （91 行，md5 c03f087b…）刷入，PACKAGE-NOTE 增 refresh 节；八格仍 0/8 如实。
- 本段后续 read_dir + 性能版 sagrep 与本文件在第二轮刷新一并入两分支（见 §5）。

## 3. read_dir 表面立项

- 新分支 `rust2asm-read-dir`（基底 d4f72c8，worktree
  /media/vdb/ruili/49323/sarust-work，共享树未动）：
  - `07de569338774d779dfa9d7e5496b2d67e736896` feat: std::fs::read_dir 表面，推远端核头一致。
  - `95e64d8d005e523b1957c9e660e04ce152233f6c` perf: split index_of + view parts（§4），推远端核头一致。
- 形（具名特殊形，与原生差异明示）：
  `std::fs::read_dir(path) -> Result<Vec<DirEntry>, i32>` 急切收集
  （原生 `io::Result<ReadDir>` 迭代器、逐项 `io::Result<DirEntry>`）；
  entry `.path()` / `.file_name()` 返回 owned String（原生 PathBuf/OsString），
  `.is_dir()` / `.is_file()` 扁平化原生 `file_type().is_dir()/is_file()`；
  错误型 i32 = SA_STD_ERR，与 49029 三表面一致。
  helper `rsa_fs_read_dir` 走 wrap `sla_fs_read_dir_entries`（cap 1,000,000 项，
  readdir 序，kind 1=file/2=dir/3=symlink 实测，不存在目录 Err(3)）。
- lib 单测 534 passed / 0 failed（533 + 新增 read_dir 发射测）。
- 安全记录：read_dir wrap 当前**未做 host-authority 门控**——无 policy 上下文
  也能列目录（实测），与 read_to_string 无 policy Err(10) 不一致。
  本段只记录未修（sa_std 侧门控归属待裁）。
- sagrep.rsa 接 `-r` / `--files`（644 行，md5 a230bcd8…；sagrep.sla 701 行
  md5 3b15cd03…）：深度优先 readdir 序，符号链接条目跳过（GNU -r 只跟
  命令行链接），隐藏文件包含（GNU -r 包含；rg --files 跳过，记录差异），
  `-r` 无操作数默认 `.`（输出带 `./` 前缀，与 GNU 无前缀有差异，记录）。
- 对拍 GNU grep -F（stdout 逐字节 + rc）：递归 plain/-n/-l/-c/无命中 rc1/
  空目录 rc1/单文件/嵌套/尾斜杠 9 项 MATCH；原 MATCH 15 项复测 15/15 不回归。
  `--files tree` 列 4 文件 rc0、空目录 rc1、不存在 rc2
  （`sagrep: nope: error 3`，诊断走 stdout 为 eprintln 既有缺口）；
  `-r` 不存在路径 rc2；无 policy 时 `-r` 因文件读 Err(10) rc2，
  `--files` 因 read_dir 未门控 rc0（见上安全记录）。

## 4. 平方级性能优化

定位（10KB/100KB 同形语料，57 字节/行）：
- fs read_to_string + len：0.01s / 0.01s（线性，非根源）。
- contains 全文：0.01s / 0.01s（非根源）。Vec push 100k：0.01s（非根源）。
- split("\n") 计数：10KB 3.53s、100KB >35s timeout（根源在 split helper）。
- 单字符 helper 形状复现：10k 次 str_from_rune+str_concat = 3.29s
  （~330us/次，runtime owned-buffer 分配）；index_of+slice 形状
  100KB split = 0.05s。
- 每 part owned copy 亦贵：1MB/17544 parts，owned copy 2.8–3.3s vs view 0.09s。

根修（前端 lowering 侧，未改 SLA 本体）：
- 单字符 split helper 由逐 rune str_from_rune+str_concat 改为
  `sla_string_index_of` + `str_slice`（与多字符臂同形）。
- 单/多字符臂 parts 改为 str_slice **view**（原生 Rust split 本就是 &str view），
  取代 D-IMPL-4-G1-R1 的 owned-copy 保证；生命周期前端未强制为记录缺口
  （receiver rebind 后 parts 仍读旧 buffer，runtime 不释放/不改写，
  当前可观测结果不变）。此语义变更待 muse 裁定确认。
- lib 534/534；MATCH 15 与递归 9 项不回归。

修后曲线（sagrep -c / plain，timeout 60s）：
- 10KB：0.01s；100KB：0.02–0.03s；1MB：0.13–0.27s；
  10MB：1.38–1.98s；100MB：-c 无命中 19.58s、-c 全命中 13.26s、
  plain 全命中输出 21.68s（修前 10KB 3.26s、100KB >120s timeout）。
- 5000 小文件树（50 目录 × 100）：--files 2.38s（5000 行）、
  -r -l 13.36s（500 行，与 GNU 行数一致）、-r plain 13.60s。
  对照 GNU grep -r -l 0.05s、rg --files 0.01s——仍慢两个数量级，
  剩余成本为逐行 index_of/contains 与逐文件/逐行 format 分配，未编造比值外推。
- 八格口径更新：100MB 低/高/-c 三格已可在 30s 内完成；-i 仍无折叠路 rc2；
  递归/5000 小文件/-l/--files 四格已有表面且 5000 树读数如上。
  正式八格 verify.py 语料/口径未在本段复跑，不宣称八格通过。

## 5. 第二轮刷新与卡点/待裁

- 第二轮刷新把 read_dir+性能版 sagrep.rsa/.sla 与本文件刷入两交卷分支
  （提交号见 PACKAGE-NOTE refresh 节与汇报）。
- 待裁：(1) split view parts 取代 G1-R1 owned-copy 是否接受；
  (2) read_dir 未门控是否立门控段（sa_std 侧）；
  (3) -r cwd `./` 前缀与 GNU 差异是否修（helper 路径拼接语义）；
  (4) -i 折叠仍缺，八格正式复跑待 verify 口径确认。
- 既有缺口未动：eprintln、sla_env_argc 符号、空 argv 丢弃、插件版 sa
  format 视图 CodegenError。
