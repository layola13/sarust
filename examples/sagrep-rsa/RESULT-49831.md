# RESULT — muse 49831 段 (2026-12-12)

派段原文：「ruili下一段stdin批量与-i单趟。」
结论先行：**stdin 批量直读 + -i 单趟落地，语义不变**。
新立表面两项（49710 遗留登记、49831 裁做）：字符串切片
`&s[lo..hi]` 与 `usize` 类型映射（-> SLA u64），均为原生
Rust 形。100MB 全命中（同轮三方、min of 5、load 9.8–11.7，
他段并行争用大，读数含争用不外推）：
plain 输出 2.638s（rg 0.215，12.3x）、
-i 输出 3.245s（rg 0.366，8.9x，基线 3.385）、
-i -n 3.738s（rg 0.467，8.0x，基线 4.200）、
stdin plain 输出 2.886s（rg 0.215，13.4x，基线 2.978）、
stdin -i 输出 3.435s（rg 0.316，10.9x，基线 4.094）、
stdin plain -c 1.624s（rg 0.166，9.8x，基线 2.074）、
stdin -i -c 1.775s（rg 0.316，5.6x，基线 2.023）。
仍慢于 rg，未超越。plain 文件形本段未动（2.638 vs 基线
2.475 在 load 噪声内）。
证据口径：盘上产物、提交号、ls-remote 核头、全链真跑读数。
构建链同 49710：rust2asm（本段分支 rust2asm-stdin-i-49831
1305546，基底 rust2asm-scan-49710 425b314）--emit-sla ->
Rust CLI sla build-exe（cwd /root、SLA_STD_DIR=
/media/vdb/sa_all/sla/sla_std、SA_STD_DIR 与 PATH 首位 sa
均为 sci read-dir-gate-49416 ac1fac1 独立 worktree 的 Debug
自建；无 policy --files/-r rc2 error 10 校验门控在位）。
运行口径 SA_POLICY_ALLOW_ALL=1，stdout 丢弃计时；语料同
49557/49623/49710：64 字节/行全命中，MB = 1,000,000 字节。
sagrep.rsa 883 -> 863 行（md5 aabbd1d5，scan_folded 单趟
重写、pop_hit 删除）；sagrep.sla 1183 -> 1196 行。

## 1. stdin 批量（前端 helper，语义不变）

旧形：4096 字节栈块 + 逐字节 Vec<u8> push 累积 +
str_from_bytes_v 拷贝。新形 `rsa_stdin_read_to_string`：
读直接落入倍增 Vec<u64> 缓冲（预置零 push，首块 64KiB，
满后倍增、Vec 下标拷贝旧数据；&buf[0] 借用跨重绑是
BorrowConflict，探针实证），EOF 后 str_from_bytes 一次
memcpy 成 owned Str。末拷贝不能省：Vec 缓冲视图返回即
悬空（探针 q_vecdrop：返回后 churn，100000/100000 字节
被覆写）。raw 形探针（min of 5，load 约 10.5）：32MB
stdin 纯读 0.352 -> 0.221s，100MB 0.944 -> 0.697s。
空输入 Ok len 0、错误码路径、无尾换行、NUL/binary 语义
与旧形一致（专项对拍见 §3）。

## 2. -i 单趟（切片表面 + sagrep.rsa 重写）

- 切片表面：`&s[lo..hi]`（及裸 `s[lo..hi]`）在可证字符串
  接收者上降为 `rsa_str_slice` 检查视图：lo>hi、hi>len、
  lo/hi 落 UTF-8 续字节（0x80–0xBF）均按 rustc panic
  （PANIC: code=32 写 stderr、exit 101，同 Vec 下标 OOB
  口径，探针实证 rc=101）。结果是接收者缓冲的零拷贝视图，
  别名面同 split parts 既有口径，生命周期前端未强制
  （同 split 登记缺口）。BorrowPass classify_ref 与
  escaping-borrow 两处镜像同步（切片视图不是借用）。
  开区间 `s[..hi]`/`s[lo..]`/`s[..]` 解析器仍响亮拒绝，
  Vec 切片被 typeck E0277 拒绝，均登记未立。
- `usize` 映射：原生下标/长度类型（typeck 本已推导
  `.len()` 为 usize），64 位目标映射 SLA u64；is_int_ty、
  别名防影子表同步。
- sagrep.rsa scan_folded 单趟：整文折叠一次，流式走折叠
  行并跟踪字节 offset，命中行以
  `&text[offset..offset + fline.len()]` 切原行直接输出；
  hit Vec 收集 + 反转 Vec + 第二趟 split 全删。count/list/
  binary 判定与输出顺序同 plain scan 形。空模式、尾行
  无换行、binary、-c/-l/-n/前缀组合语义不变（§3）。

## 3. 验证

- lib 测试 546/546（544 + 2 新：切片 helper 发射形、
  Vec 切片拒绝；stdin 批量形断言并入既有测试）。
- 对拍五组（49710 套件换新二进制）：match15 15/15、
  recursive9 9/9、-i 13/15（2 既有 DIFF：i_binary 诊断
  通道、i_nonascii_café 非 ASCII 不折叠）、前缀 14/14
  （8+6）、--files 8/8；无 policy --files/-r 仍 rc2
  error 10。不回归。
- stdin 专项 18 格（空、空 -c/-i、无尾换行、仅换行、
  NUL 三形、-i -c/-l、dash、200KB 长行、万行 -i、CRLF、
  UTF-8、恰 64KiB/128KiB 边界）：与修前基线逐字节 + rc
  18/18 全等；与 GNU grep 16/18，2 DIFF 为 stdin binary
  诊断通道（既有，基线同形）。
- 切片探针全链：基本切片、空切片、单趟形（offset 跟踪
  打印原行）全对；字符边界违规 rc=101 + PANIC code=32。

## 4. 100MB（全命中语料，stdout 丢弃）

同轮三方 min of 5（load 9.8 -> 11.7）：

| 形 | 新 | 基线（49710 形） | rg | 比值 |
|---|---|---|---|---|
| plain 输出 | 2.638 | 2.475 | 0.215 | 12.3x |
| -i 输出 | 3.245 | 3.385 | 0.366 | 8.9x |
| plain -c | 1.473 | 1.425 | 0.166 | 8.9x |
| -i -c | 1.623 | 1.622 | 0.316 | 5.1x |
| plain -n | 3.089 | 3.084 | 0.316 | 9.8x |
| -i -n | 3.738 | 4.200 | 0.467 | 8.0x |
| stdin plain 输出 | 2.886 | 2.978 | 0.215 | 13.4x |
| stdin -i 输出 | 3.435 | 4.094 | 0.316 | 10.9x |
| stdin plain -c | 1.624 | 2.074 | 0.166 | 9.8x |
| stdin -i -c | 1.775 | 2.023 | 0.316 | 5.6x |

plain 文件形未动，新/基线差在 load 噪声内；收益集中在
stdin 形与 -i 输出形（单趟省 hit Vec + 第二趟 split，
stdin 省逐字节累积）。仍慢 rg 约一个数量级，未超越 rg。

## 5. 交卷刷新

- sarust `sagrep-rsa-submit-49267`（examples/sagrep-rsa）
  与 sala 同名分支（demos/grep-rsa）刷入新 sagrep.rsa +
  sagrep.sla + 本文件，PACKAGE-NOTE 增 refresh8 节。
  提交号与 ls-remote 核头见汇报。
- 本文件落 /media/vdb/ruili/sagrep-rsa/RESULT-49831.md；
  sagrep.rsa / sagrep.sla 同步该目录。

## 6. 遗留登记（未擅自改）

- 开区间切片 `s[..hi]`/`s[lo..]`/`s[..]` 未立（解析器
  响亮拒绝）；Vec 切片未立（typeck E0277）。登记待裁。
- 切片视图生命周期前端未强制（同 split parts 缺口）；
  接收者重绑后旧视图读旧缓冲，runtime 不释放不改写，
  今日可观察结果不变。登记。
- stdin 末拷贝保留（Vec 视图悬空探针实证）；若将来有
  owned-buffer 分配表面可再省一次 memcpy。登记。
- 空模式与 GNU 不同（既有，基线一致），未改。
- 读缓冲零拷贝别名面、BufWriter 偏差面、push_str 本体、
  SLA fmt 整数、-i 非 ASCII 不折叠、eprintln 诊断通道、
  sla_env_argc、空 argv 丢弃、插件版 sa format 视图
  CodegenError、read_dir 台账 stage、Windows w05、sla
  委托 PATH sa 校验：既有缺口未动。
