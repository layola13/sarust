# RESULT — sagrep rsa IO 表面段 (muse 49029)

- 任务：为 rust2asm 立 argv 值形 / fs 读 / stdin 读三项表面，使 sagrep.rsa
  输入口打通；与 GNU grep -F 对拍；八格读数（verify.py 口径）。
- 驱动分支：`rust2asm-argv-fs-stdin`（基底 5694049），本地提交未推送：
  - `a39edff` feat: argv collect + fs/stdin read_to_string IO surface
  - `d4f72c8` fix: args collect 不再发射 count helper
    （count helper 调 `sla_env_argc()`，当前 sla_std/wrap/env.sla 无此符号，
    collect-only 程序会因此 build 失败；count 形本身仍受此影响，记缺口）
- 改动文件：仅 `rust2asm/src/lower.rs`（+395/-3 后续小修）。
  lib 单测 533 passed / 0 failed（含新增 4 测：collect/fs/stdin 发射、
  其他 std::fs::/std::io:: 路径响亮拒绝）。
- 程序：`/media/vdb/ruili/sagrep-rsa/sagrep.rsa`（390 行，
  md5 7a94687bfd132e4e7d360cba25b3b7ad），即 sala-ready 源码；
  未复制进 sala（49059 条件是超越 rg，本段未达成，见八格）。

## 三项表面（原生 Rust 形，错误型 i32 = SA_STD_ERR）

- `std::env::args().collect()` -> `Vec<String>`，helper `rsa_args_collect`
  解析 `sla_env_args_json()`（含转义/代理对）。
  运行时缺口：args JSON 丢弃空字符串 argv 项，空 pattern 到不了程序
  （实测 `sagrep "" text.txt` 把 text.txt 当 pattern 读 stdin）。
- `std::fs::read_to_string(path)` -> `Result<String, i32>`，helper
  `rsa_fs_read_to_string`，cap 1,000,000,000 字节。
  无 policy 上下文时 Err(10) PERMISSION_DENIED，程序 exit 2（实测）；
  `SA_POLICY_ALLOW_ALL=1` 时可读（stderr 有 audit trace）。
  文件不存在 Err(3)，exit 2。
- `std::io::read_to_string(std::io::stdin())` -> `Result<String, i32>`，
  helper `rsa_stdin_read_to_string`，分块 `sla_io_read`。
- 其他 `std::fs::` / `std::io::` 路径、裸 `std::io::stdin()`、
  裸 `std::env::args()` 均响亮拒绝并指明已立表面。

## 全链与对拍（GNU grep -F，SA_POLICY_ALLOW_ALL=1）

链：rust2asm --emit-sla -> Rust CLI sla build-exe
（`/media/vdb/sa_all/sla/target/debug/sla`，SLA_STD_DIR=/media/vdb/sa_all/sla/sla_std，
SA_STD_DIR=/media/vdb/ruili/sci-tls-gate/sa_std，sa 在 PATH）-> 真跑。
注：插件版 sa build-exe 对 format 视图形报 CodegenError（语料
str_n04b_split 亦然），本段全链用 Rust CLI；插件问题记缺口待查。

MATCH（stdout 逐字节 + rc 相同）15 项：
file plain / -n / -c / -l / -Fnc 多文件 / 无命中 rc1 / 空文件 rc1 /
字面 a.b / `-- -leading` / stdin -n / stdin plain / stdin -c /
binary -c / binary -l / 混合 text.txt+`-`（前缀 `(standard input):`）。

DIFF 仅通道（内容等价，eprintln 缺口，诊断走 stdout）：
binary plain（`Binary file binary.bin matches`，rc0）、
absent（`sagrep: absent.txt: error 3`，rc2）、
text+absent（命中行相同 + 诊断行，rc2）、usage（rc2）。
`-q` 本程序报 unsupported option rc2（verify 规格口径；GNU -q 是 quiet）。

不能跑（响亮拒绝 rc2，不谎报）：
- `-i`：无折叠路（缺口 7）。程序级折叠试过三形均被子集墙挡：
  String.push(char) 降低成 Vec push 被 SLA checker 拒；
  format 拼接 moved view；Vec<i32> 索引 helper u64/i64 类型不一致。
- `-r` / `--files`：需目录列举表面（read_dir），不在 49029 三项内，
  未擅自立新特殊形，待 muse 登记裁决。

## 八格（verify.py 口径）

0/8 可跑，不编造比值：
- 低命中 / 高命中 / -c / -i（100MB 单文件）：超时。
  实测同形语料 10KB 文件 3.43s、100KB >60s（timeout 杀），
  呈平方级增长（fs/stdin helper 逐字节 Vec<u8> + str_from_bytes_v
  与 split collect 逐字 str_concat 均为平方嫌疑，未定位到单点）；
  verify.py 单跑 timeout 30s，100MB 格无可能。
  rg 14.1.0 在本机可用，但 rsa 侧无完成读数，比值不成立。
- 递归 / 5000 小文件 / -l（sci src 递归）/ --files：无 read_dir 表面。

## 剩余缺口

1. eprintln! 无 SLA 形，诊断走 stdout（缺口 4 原样）。
2. Vec<String> 元素拷贝无子集形：索引绑定 move 元素、index.clone()
   被 Vec 白名单拒、for-in 元素类型未证明；sagrep 用 pop+反转绕行。
   match 臂内赋值语句解析不支持；char == 字面量误判 string eq；
   chars() 的 c 降低为 Str，c as i32 产生 Str<<32 类型错。
   均为既有子集墙，本段以程序形绕行并记录，未扩驱动范围。
3. -i 折叠、-r/--files 目录列举（见上）。
4. 运行时 args JSON 丢空 argv；count helper 的 sla_env_argc 符号缺失；
   插件版 sa 对 format 视图 CodegenError。
5. 性能平方级：helper 逐字节构造与 split collect 需专门优化段，
   否则八格永远超时，与 rg 无可比性。

## 复现

    rust2asm --emit-sla sagrep.rsa sagrep.sla
    SLA_STD_DIR=/media/vdb/sa_all/sla/sla_std \
    SA_STD_DIR=/media/vdb/ruili/sci-tls-gate/sa_std \
    PATH=/media/vdb/ruili/sci-tls-gate/zig-out/bin:/home/ctyun/.local/zig-0.17.1:$PATH \
    /media/vdb/sa_all/sla/target/debug/sla build-exe sagrep.sla -o sagrep-rsa-bin
    SA_POLICY_ALLOW_ALL=1 ./sagrep-rsa-bin -n needle text.txt
