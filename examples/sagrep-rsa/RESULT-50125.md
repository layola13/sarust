# RESULT — muse 50125 段 (2026-12-12)

派段原文：「ruili下一段-c扫描面。」
结论先行：**-c 最大单项不是扫描而是读入**（0.466s/100MB，
占 plain -c 一半以上，在 sci 运行时里，前端动不了，登记待裁）；
前端可修两项已落地：单 needle 融合 hit 扫描并入 memchr
单趟、逐行 part 视图 inline 去 str_slice 调用。
100MB（同轮三方轮转、min of 5、load 13.7 -> 12.5，他段
并行争用，读数含争用不外推）：
plain -c 0.866s（基线 0.917，rg 0.165，5.2x）、
-i -c 1.019s（基线 1.122，rg 0.316，3.2x）、
plain 输出 1.421s（基线 1.424，rg 0.216，6.6x）、
-i 输出 1.974s（基线 1.871，rg 0.367，5.4x；中位
2.175/2.028，噪声内不宣称收益）、
plain -n 2.076s（基线 2.349，rg 0.370，5.6x）、
无命中 plain -c 0.847s（rg 0.050）、-i 无命中 -c 1.121s
（rg 0.065）。仍慢于 rg，未超越；sala demos 条件未达成。
证据口径：盘上产物、提交号、ls-remote 核头、全链真跑读数。
构建链同 50061：rust2asm（本段分支 rust2asm-c-scan-50125
4e12022，基底 rust2asm-i-fold-output-50061 34e784d，仅
rust2asm/src/lower.rs +190/-5）--emit-sla -> Rust CLI sla
build-exe（cwd /root、SLA_STD_DIR=/media/vdb/sa_all/sla/
sla_std、SA_STD_DIR 与 PATH 首位 sa 均为 sci
read-dir-gate-49416 ac1fac1 独立 worktree 的 Debug 自建；
无 policy rc2 error 10 校验门控在位）。
运行口径 SA_POLICY_ALLOW_ALL=1，stdout 丢弃计时；语料同
49557 起：64 字节/行全命中，MB = 1,000,000 字节。
sagrep.rsa 未改（864 行 md5 77a86552）；sagrep.sla
1631 -> 1627 行（合并单趟）。

## 1. 成本分解（探针，动手前）

基线 plain -c ~0.87-0.92（load 7.3-9.3 多轮）拆账：
- 读入（rsa 探针 read_to_string 后只打印）：0.466s，
  最大单项。fs 读在前端已是零拷贝视图（49710），成本在
  sci sa_std 的 sa_fs_read_to_string：readWholeFile +
  utf8ValidateSlice 全文校验，且 harness 的 sa 是 Debug
  自建。cat 同文件 0.033s、rg 长行 -c 0.033s 为地板参照。
- hit 第二趟字扫描：关 hit 扫描变体 0.675，差 ~0.24。
- 逐行 str_slice 调用：inline 视图变体 0.718，差 ~0.20。
- 两者都关 0.568；长行（64KB/行）命中 -c 0.569 与之吻合，
  即读入+memchr+循环地板 ~0.57，其中 memchr+循环 ~0.10。
- -i 折叠增量：-i -c 比 plain -c 多 ~0.15-0.20（50061
  测 ~0.29，含噪声），折叠两趟未动（既有登记）。
裁决：前端最小根修 = 合并单趟 + inline 视图；读入项
登记待裁（sci 侧：UTF-8 校验/Debug 运行时/字节表面，
均不在本段前端面内，不擅自立形）。

## 2. 修法（全在 rust2asm/src/lower.rs）

1. 单 needle 合并单趟：split_terminator 融合形恰一个
   needle 时，hit 候选检查并入 memchr 字循环——每字同时
   测分隔符与 needle 首字节，命中后只扫分隔符；分隔符
   字内候选以分隔符位置为界，尾字节循环双测。候选验证
   可越 part 尾读（以 src.len-needle.len 为界）：needle
   含分隔符字节时 part 内不可能命中，hoist 期 mok=0 跳过
   全部候选工作（结果恒 0，与旧形一致）；needle 不含
   分隔符时越界验证必在分隔符字节处失败，精确。多
   needle 保持逐 needle 第二趟扫描（登记）。
2. part 视图 inline：split 与 split_terminator 两流式臂
   的 str_slice(src, lo, hi) 改 Str { ptr: src.ptr + lo,
   len: hi - lo }（界由构造保证），去逐行 helper 调用。
语义不变、不扩子集表面；无命中路径仍单趟线性（守住
50061 的 bound 修复，无平方级回退）。

## 3. 验证

- lib 558/558（557 + 1 新测：双 needle 不合并；融合测
  补合并断言，split 测断言更新为 inline 形）。
- 对拍五组不回归：match15 15/15、recursive9 9/9、
  -i 13/15（既有 2 DIFF：i_binary 通道、i_nonascii_café）、
  prefix 14/14（8+6）、--files 8/8、无 policy rc2 error 10。
- stdin 专项 18/18 vs 基线（16/18 vs GNU，2 既有 DIFF）。
- 边缘 105 格：105/105 vs 基线；97/105 vs GNU，8 DIFF
  均既有（binary 通道 5、空 argv 丢弃 3）。
- 合并形角落差分 vs 基线二进制 1080/1080：随机小文件
  （0-1000 字节、含 needle 注入）x 9 pattern（含含换行
  needle、超长 needle、空 pattern）x 4 flag 组，rc+stdout
  逐字节一致。

## 4. 偏差 / 遗留登记（待裁）

- 读入 0.466s/100MB 是 plain -c 第一大项（新版 0.866
  中占一半以上）：sci sa_std sa_fs_read_to_string 的
  readWholeFile + utf8ValidateSlice，harness sa 为 Debug
  构建。是否立段（校验快路/Release 运行时/字节读表面）
  待 muse 裁；前端 read_to_string 已零拷贝，无可再削。
- 多 needle 融合仍第二趟扫描；合并形扩多 needle 待裁
  （sagrep 只用单 needle，收益面小）。
- -i 折叠两趟（~0.15-0.29s）未动：无未初始化分配表面
  融合拷贝与折叠，既有登记不变。
- 输出剩余成本：每命中行 1 次 rsa_buf_write_ln + 逐字
  拷贝，内联 append 发射形待裁（50061 登记不变）。
- 既有遗留不变：融合界、别名洞、空字符串 argv 丢弃、
  binary 诊断通道、非 ASCII 不折叠、sla build-exe PATH
  sa 校验、read_dir 台账 stage、Windows w05。
- 仍慢于 rg（plain -c 5.2x、-i -c 3.2x、plain 6.6x、
  -i 5.4x）；超越 rg 后入 sala demos + 六端对照条件
  未达成。

## 5. 复现

段树 /media/vdb/ruili/50125（sarust 分支
rust2asm-c-scan-50125 4e12022 已推远端 ls-remote 核头；
sci-work 为 read-dir-gate-49416 ac1fac1 拷贝）。
驱动：cargo build/test --offline（stable 1.75.0，
HOME/CARGO_HOME 在段树下，target-dir 段树下；cargo test
不刷新 bin，构建 sagrep 前先 cargo build）。
sagrep：bash build.sh sagrep.rsa sagrep50125（emit-sla ->
sla build-exe，口径见首段）。分解 decomp.py/decomp2.py/
decomp3.py + p_read/p_lines/p_contains.rsa 探针、proto.py
（SLA 合并原型）；对拍 test49885.py、teststdin49885.py、
edge105.py、corner50125.py；读数 bench50061.py（100MB
轮转 min of 5，new/base/rg 同轮，无命中仅 new/rg；
bench50125*.log 三轮，load 22->12，RESULT 取第三轮）。
语料 gen.py 64 字节/行全命中。段末清自有 cargo-target/
sci-work/语料/二进制；df 前 37G 可用（93%），段中最低
35G，清理后见交卷记录。
