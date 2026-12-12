# RESULT — muse 49416 裁定段 (2026-12-12)

裁定原文：「split view 接受 read_dir 门控立段 i 折叠路开段。」
三项处置：split view parts 语义接受（登记，无代码变更）；read_dir
host-authority 门控立段完成；sagrep `-i` ASCII 折叠路开段完成。
证据口径：盘上产物、提交号、ls-remote 核头、全链真跑读数
（SA_POLICY_ALLOW_ALL=1，Rust CLI sla build-exe，cwd /root、产物
/root/sagrep49416，SA_STD_DIR 指向门控 sci 树
/media/vdb/ruili/49416/sci-work/sa_std，SLA_STD_DIR
/media/vdb/sa_all/sla/sla_std）。

## 0. split view 裁定登记

- muse 49416 接受 split view parts 取代 D-IMPL-4-G1-R1 owned-copy
  保证（49323 RESULT §4 待裁项 1 关闭）。本段无代码变更；
  生命周期前端未强制仍为记录缺口（parts 在 receiver rebind 后读
  旧 buffer，runtime 不释放/不改写，可观测结果不变）。

## 1. read_dir 门控（sci 侧）

- wrap 定位：`sla_fs_read_dir_entries`（sla_std/wrap/fs.sla 薄
  wrap）→ `sa_fs_read_dir_entries`（sci
  src/runtime/sa_std/fs.zig）；`sa_std_fs_read_dir_entries`
  （std_fs.zig）委托之并先清零 out 句柄。兄弟入口
  `sa_fs_read_dir_json` 同为未门控列目录面，一并补门（只堵
  entries 会留 json 旁路），`sa_std_fs_read_dir_json` 同样继承。
- 门的形式：既有中心门 `policyAllows(.{ .fs = .{ .path = path,
  .write = false } })`（列目录是读，与 sa_std_fs_open_read /
  read_to_string 同口径），拒返回 SA_STD_ERR_PERMISSION_DENIED
  (10)，在触碰文件系统之前。无新规则。
- 提交：sci 分支 `read-dir-gate-49416`
  `ac1fac191b6723c95d03ab070febf921e97edffa`（基底 main
  66788a2，3 文件 +168：fs.zig +10、探针
  tools/policy/fs-read-dir-gate.{c,sh} +158），已推远端
  layola13/sci，ls-remote 核头一致。未并入 main，待集成。
- 探针（六臂 missing/denied/read-only/scoped/managed-all/trusted，
  Debug 库，zig cc 链接）：
  - 基线库（sha256 f33cefdd…）missing 臂 4 项 FAIL：
    entries/json/std 委托无 policy 均 status 0 列出条目，
    不存在目录 status 3 —— 洞复现。
  - 门控库（sha256 4b25cf77…）30 PASS / 0 FAIL：missing/denied/
    scoped（write-only allow-list）三臂 entries+json+委托全拒
    10 且 out 句柄清零；read-only/managed-all/trusted 三臂可列
    （entries 计数 2、json 非空）；不存在目录 allow 臂仍
    NOT_FOUND (3) 不变，deny 臂先拒 10。
  - 回归：fs-mutation-gate 探针在门控库上 142 PASS / 0 FAIL。
  - `zig fmt --check` fs.zig 通过；`zig build sa-std-static
    -Doptimize=Debug` rc=0，`zig build -Doptimize=Debug` rc=0。
- sagrep 层验证（门控库全链）：无 policy `--files tree` rc2
  `sagrep: tree: error 10`（修前 rc0 列文件）；无 policy
  `-r -F needle tree` rc2 error 10；allow-all `--files tree`
  rc0 列 3 文件；allow-all `--files nope` rc2 error 3 不变。
- 台账：surface-ledger.tsv 中 4 个 read_dir 入口仍 unreviewed，
  stage 翻转与摘要刷新待 dot/集成人（与 fs 门段同口径），本段
  未改台账。Windows w05 侧同名入口未动（本段只做 Linux 中心门
  所在 fs.zig；w05 是否同洞待查登记）。

## 2. -i 折叠路（前端 + sagrep）

- 前端新表面：`.to_ascii_lowercase()`（原生 Rust 形，ASCII-only
  std 语义：A-Z→a-z，其余字节含 UTF-8 ≥128 原样拷贝），降为
  helper `rsa_str_ascii_lower`（__slice_view 读字节 + Vec<u8> +
  str_from_bytes_v），receiver 须 proven string（同 trim 规则）；
  `.to_lowercase()`（Unicode 折叠）仍大声拒绝。提交：sarust
  分支 `rust2asm-ascii-lower-49416`
  `c0495840d8ad50412ac186d2ed898b1f69c0e56a` +
  `e960ef3f80aa2f7fbc6f15c52101e1d8a82ec5c6`（基底
  rust2asm-read-dir 95e64d8d，lower.rs），已推远端
  layola13/sarust，ls-remote 核头一致。lib 单测 538 passed
  （534 + 新增 4：raw/&str receiver 发射、int receiver 拒绝、
  to_lowercase 拒绝）。
- sagrep.rsa（755 行，md5 faa37b6d…；sagrep.sla 794 行，md5
  912eb719…）：main 折叠 pattern 一次；scan 在 -i 时整文折叠
  一次、收集命中行号、第二遍打印原行（scan_folded）。
  逐行折叠版实测平方级（1MB 2.7s、10MB >120s timeout，
  runtime 分配器），整文版消除之。顺带修 `--` 在 pattern 之后
  被当文件的问题（`grep -F needle -- -leading`，本段对拍复现
  DIFF 后修，match15 该例恢复 MATCH）。
- 对拍 GNU grep -F（stdout 逐字节 + rc，allow-all）：
  - 原 match15：15/15 MATCH（不回归）。
  - 递归 9：9/9 MATCH（不回归，allow-all 下门控不影响）。
  - -i 15 例：13 MATCH；2 DIFF 均为登记差异——
    (a) i_binary：命中与 rc 一致，诊断通道不同（sagrep
    stdout `Binary file … matches`，GNU grep 3.11 走 stderr
    `grep: …: binary file matches`，eprintln 既有缺口）；
    (b) i_nonascii_cafe：pattern `café`，sagrep 只命中
    `café lower`，GNU 另命中 `CAFÉ line`（É 非 ASCII 折叠，
    本实现 ASCII-only，如实登记）。
  - -i 覆盖：plain/大写 pattern/混合 pattern/-n/-c/-l/组合
    旗标 `-Fin`/无命中 rc1/stdin/-r/-r -c/-r -n。
- 性能（同形语料 60 字节/行，全命中）：1MB plain -c 0.16s /
  -i -c 0.17s / -i plain 0.30s；10MB plain -c 1.55s / -i -c
  1.67s / -i plain 2.86s。-i 与 plain 同级。正式八格
  verify.py 未在本段复跑，不宣称八格通过。

## 3. 交卷刷新

- sarust `sagrep-rsa-submit-49267` 与 sala 同名分支刷入新
  sagrep.rsa/.sla + 本文件（提交号见 PACKAGE-NOTE refresh 节
  与汇报），ls-remote 核头。
- 本文件落 /media/vdb/ruili/sagrep-rsa/RESULT-49416.md；
  sagrep.rsa/.sla 同步该目录。

## 4. 遗留缺口（登记，未擅自改）

- `-r` 无操作数默认 `.` 输出带 `./` 前缀（GNU 无前缀），
  muse 未裁。
- `--files` 含隐藏文件（rg --files 跳过），muse 未裁。
- -i 非 ASCII 不折叠（见 §2 DIFF b）；Unicode 折叠
  `.to_lowercase()` 未立表面。
- eprintln 缺口（诊断走 stdout，含 binary matches 通道差异）、
  sla_env_argc 符号、空 argv 丢弃、插件版 sa format 视图
  CodegenError：既有缺口未动。
- read_dir 台账 stage、Windows w05 同名入口门控：待裁/待查
  （见 §1）。
- 相邻未门控面（只记录）：sa_fs_write_file_base64、
  sa_fs_make_dir*、sa_fs_create_dir*、sa_fs_symlink、
  sa_fs_copy_file、sa_fs_set_permissions、sa_fs_set_times_ms
  （fs 门段已登记，本段未动）。
