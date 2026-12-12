# RESULT — sagrep rsa 第一版 (muse 48971 / 48979)

- 任务：各前端各实现一次 sagrep 验真能力；rsa 归 ruili。规格：sala demos/grep
  （字面搜索、-r/-n/-i/-c/-F/-l/--files、stdin、二进制处理、grep 形输出与退出码）。
  交卷口径：08:27 前第一版（能跑 + 对拍结果 + 八格初测 + 缺口清单）。
- 工作目录：/media/vdb/ruili/sagrep-rsa/（本人目录，符合 48990 磁盘口径；语料未复制）。
- 驱动：/media/vdb/sa_all/sarust/rust2asm/target/debug/rust2asm（2026-12-09 构建，
  未改）；链：rust2asm --emit-sla -> sa build-exe（sci-tls-gate/zig-out/bin/sa，
  0.0.1-66788a2）-> 真跑。stable only。

## 能跑的部分：搜索核探针 sagrep_core.rsa（v3）

- 链路全通：parse OK -> emit-sla OK -> build-exe OK -> 真跑 rc=0。
- 6 行 fixture（needle/NeEdLe/not it/needle needle//last needle），pattern "needle"：
  - rsa 输出（core.out）：`1:needle` / `4:needle needle` / `6:last needle` / `count=3`，rc=0。
  - GNU grep -F -n 同内容：3 行逐字节相同（diff 空）；grep -F -c = 3。
  - 结论：contains 字面匹配 + -n 行号 + -c 计数语义与 GNU grep -F 一致（字面量输入口径）。
- 探针为达此结果绕过的两个墙（均记入缺口，不是静默降级）：
  - Vec<String>.push(Str) 被 SLA checker 拒（见缺口 5）；改用字面量行 + helper 逐行 check。
  - split() 借 text 跨循环被 M4 checker 拒（见缺口 6）；改逐行字面量调用。

## 完整程序 sagrep.rsa：解析过，降低停在输入口

- `rust2asm sagrep.rsa`：ok，4 items。`--emit-sla` 在 GAP-1 处响亮拒绝，程序本体
  （scan_lines/line_matches，-n/-c/-l/-i 结构）已按子集惯用法写好，待输入口径打通即续。
- 降低途中顺带钉死的子集行为（均有报错原文，见缺口 1-4 的前置项）：
  - eprintln! 无 verified SLA 形 -> 改 println!（stderr 口径缺口，见缺口 4）。
  - usize 无 SLA 映射 -> 改 u64。
  - &String 参数 -> 改 &str 参数；&str 参数传 String 值直接传（不加 &）。

## 缺口清单（响亮拒绝原文，逐条可复现）

1. **argv 字符串无值形（致命，堵死 CLI）**：`std::env::args()` 只有 .count()；
   lower.rs: `in fn 'main': std::env::args() has no value form in v1; use .count()`；
   且 `.collect()` 不在 M3 Vec 白名单：
   `in fn 'main': method '.collect()' is not on the M3 Vec whitelist (SLA Vec surface: push/pop/remove/len only)`。
   后果：pattern/flags/文件列表无法从命令行读入。
2. **无文件读**：lowerer 内无 std::fs::read / File 形；fs 读走 sa_std 投影只在 PLAN §1，
   驱动未实现。后果：-r/文件参数/--files 无法落地。
3. **无 stdin 读**：同上，无 stdin 读形。后果：无文件时读 stdin 的 grep 默认行为无法落地。
4. **eprintln! 无 SLA 形**：`in fn 'usage': eprintln! has no verified SLA form in v1; use println!`。
   后果：usage/报错只能走 stdout，与 grep 的 stderr 口径不符（PLAN 称 eprintln! 为内建形，
   与 lowerer 现状不一致，需 muse 裁定/登记）。
5. **Vec<String>.push(Str) 被 SLA checker 拒**：
   `Type Check Error: failed to verify types: checkExpr failed at call push with 2 args`。
   字面量 push 与 format! 结果 push 均拒；整数 Vec push 不受影响（M3 样例只覆盖整数）。
   后果：行表不能用 Vec<String> 攒。
6. **split() 借用跨循环被 M4 checker 拒**：
   `cannot borrow text[..] inside a loop / branch while borrow lines is live across it`。
   后果：整块文本 split 后逐行扫的写法不通；需另找行切分落法。
7. **-i 无折叠路**：无 to_ascii_lowercase/to_lowercase；手工 ASCII 折叠（chars() + 算术）
   未写，列为下一段工作，不静默降级（line_matches 内 ignore_case 分支现返回 false，
   探针未覆盖 -i）。
8. **二进制处理 / 退出码 2 / --files / -r**：均依赖缺口 1-3，未实现；verify.py 的
   21 小查询 + 5 规格例 + 7 三向对拍 + 递归/-l/--files + 大文件项均未跑（0 项），
   不是失败，是输入口未通。

## 正确性对拍（verify.py 口径）

- 跑通：核探针 1 组（-n 3 行 + -c 计数，逐字节等同 GNU grep -F），见上。
- 未跑：verify.py 全部（原因同缺口 1-3）。未谎报通过数。

## 八格初测（verify.py bench：低命中 / 高命中 / -c / -i / 递归 / 5000 小文件 / -l / --files）

- 0/8 可跑：二进制无法接收语料路径（缺口 1-2）。未编造比值。
- 格定义与语料口径已核：bench 用 /media/vdb/beacon-work/sci/src 递归 + 合成 5000 文件树，
  repeats=15，中位 wall / rg 比值；语料共用不复制（本次未建语料）。

## 磁盘与状态

- 本段只写 /media/vdb/ruili/sagrep-rsa/（sagrep.rsa、sagrep_core.rsa/.sla、sagrep_core_zig、
  core.out、text.txt、grep-n.out、build 日志）。未动 sarust 驱动、未动 sci 树、未碰 SAB。
- 驱动与 sci 树均未改，无提交；下一段：输入口径需 muse 裁决（argv 值形 / fs 读 / stdin 读
  是否立项、按何种特殊形登记），或改走 SLA 直写 sagrep 再由 rsa 侧复核。
