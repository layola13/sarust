# sagrep rsa package (muse 49265)
snapshot: 2026-12-12 10:41:43 CST on 25027, source dir /media/vdb/ruili/sagrep-rsa
contents: sagrep.rsa + emitted sagrep.sla, sagrep_core.*, RESULT.md (verify record, 2026-12-12 08:12, eight-grid 0/8), build logs, core/grep outputs, small fixture text.txt, patch49029.py, probe49029 sources/scripts
excluded: corpus (probe49029/big.txt), binaries (*-bin, probe executables), *.o, .sa_cache/.sla-cache, tt* in-flight probes
note: no standalone build/verify/bench script existed in the source dir at snapshot; build logs + RESULT.md carry the commands/records. Main worker still active on runnable version (tt.rsa modified 10:41 CST); sagrep.rsa/sagrep.sla stable since 10:21 CST.

## files
sagrep-rsa/PACKAGE-NOTE.md
sagrep-rsa/RESULT.md
sagrep-rsa/build-core-zig.log
sagrep-rsa/build-core.log
sagrep-rsa/core-n.out
sagrep-rsa/core.err
sagrep-rsa/core.out
sagrep-rsa/grep-n.out
sagrep-rsa/patch49029.py
sagrep-rsa/probe49029/helpers_probe.sa
sagrep-rsa/probe49029/helpers_probe.sla
sagrep-rsa/probe49029/p10_combo.sa
sagrep-rsa/probe49029/p10_combo.sla
sagrep-rsa/probe49029/p1_argv.sa
sagrep-rsa/probe49029/p1_argv.sla
sagrep-rsa/probe49029/p2_fs.sa
sagrep-rsa/probe49029/p2_fs.sla
sagrep-rsa/probe49029/p3_stdin.sa
sagrep-rsa/probe49029/p3_stdin.sla
sagrep-rsa/probe49029/p3b_stdin.sa
sagrep-rsa/probe49029/p3b_stdin.sla
sagrep-rsa/probe49029/p3c_stdin.sa
sagrep-rsa/probe49029/p3c_stdin.sla
sagrep-rsa/probe49029/p4_mut.sla
sagrep-rsa/probe49029/p4b_mut.sla
sagrep-rsa/probe49029/p4c_mut.sa
sagrep-rsa/probe49029/p4c_mut.sla
sagrep-rsa/probe49029/p5_argc.sa
sagrep-rsa/probe49029/p5_argc.sla
sagrep-rsa/probe49029/p6_fserr.sa
sagrep-rsa/probe49029/p6_fserr.sla
sagrep-rsa/probe49029/p7_fscap.sa
sagrep-rsa/probe49029/p7_fscap.sla
sagrep-rsa/probe49029/p7b_fscap.sa
sagrep-rsa/probe49029/p7b_fscap.sla
sagrep-rsa/probe49029/p8_argv.sa
sagrep-rsa/probe49029/p8_argv.sla
sagrep-rsa/probe49029/p9_stdin.sa
sagrep-rsa/probe49029/p9_stdin.sla
sagrep-rsa/probe49029/p_argc.sla
sagrep-rsa/probe49029/p_argc2.sla
sagrep-rsa/probe49029/p_argc3.sla
sagrep-rsa/probe49029/p_argc4.sla
sagrep-rsa/probe49029/p_core_env.sa
sagrep-rsa/probe49029/p_core_env.sla
sagrep-rsa/probe49029/run_p1.sh
sagrep-rsa/probe49029/run_p1b.sh
sagrep-rsa/probe49029/run_p8.sh
sagrep-rsa/probe49029/t.txt
sagrep-rsa/probe49029/t_args.sla
sagrep-rsa/probe49029/t_forsplit.rsa
sagrep-rsa/probe49029/t_forsplit.sa
sagrep-rsa/probe49029/t_forsplit.sla
sagrep-rsa/probe49029/t_idxcall.rsa
sagrep-rsa/probe49029/t_idxcall.sla
sagrep-rsa/probe49029/t_idxref.rsa
sagrep-rsa/probe49029/t_idxref.sla
sagrep-rsa/probe49029/t_idxstr.rsa
sagrep-rsa/probe49029/t_idxstr.sla
sagrep-rsa/probe49029/t_idxstr2.rsa
sagrep-rsa/probe49029/t_idxstr2.sla
sagrep-rsa/probe49029/t_idxstr3.rsa
sagrep-rsa/probe49029/t_push.rsa
sagrep-rsa/probe49029/t_push.sla
sagrep-rsa/probe49029/t_split.rsa
sagrep-rsa/sagrep.rsa
sagrep-rsa/sagrep.sla
sagrep-rsa/sagrep_core.rsa
sagrep-rsa/sagrep_core.sa
sagrep-rsa/sagrep_core.sla
sagrep-rsa/text.txt

## submission (muse 49267/49269)
Same source set submitted to: sarust branch sagrep-rsa-submit-49267 under examples/sagrep-rsa/ (base d4f72c8, rust2asm-argv-fs-stdin IO surface) and sala branch sagrep-rsa-submit-49267 under demos/grep-rsa/ (base fb058a3 main). Tar /media/vdb/ruili/sagrep-rsa-49265.tar.gz was made under 49265 before the 49267 correction and is superseded by these branches.

## refresh (muse 49323)
refreshed: 2026-12-12 11:01:47 CST on 25027, source dir /media/vdb/ruili/sagrep-rsa
- sagrep.rsa replaced with IO-surface version: 390 lines, md5 7a94687bfd132e4e7d360cba25b3b7ad
- sagrep.sla replaced with emitted SLA for that source: 489 lines, md5 6759a59400a39ce44bc500b1725951ec
- RESULT-49029.md added: 91 lines, md5 c03f087b8ace222e4ab947b133771fe9 (IO segment record; supersedes the 08:12 eight-grid reading in RESULT.md for current state)
- driver branch rust2asm-argv-fs-stdin pushed to sarust remote at d4f72c89c7f15b487de69ec12dc249177153ad04 (ls-remote verified)
- current readings per RESULT-49029.md: GNU grep -F MATCH 15, DIFF channel-only 4 (eprintln gap); eight-grid still 0/8 (100MB cells quadratic timeout, recursive cells no read_dir at that point)
- excluded as before: corpus big.txt, binaries, *.o, caches

## refresh2 (muse 49323)
refreshed: 2026-12-12 11:37:17 CST on 25027, source dir /media/vdb/ruili/sagrep-rsa
- sagrep.rsa replaced with read_dir (-r/--files) version: 644 lines, md5 a230bcd82b12c0ae52bb23e5f0a823fc
- sagrep.sla replaced with emitted SLA (split index_of+view perf fix): 701 lines, md5 3b15cd037b029bcf835a14946ceb9fc7
- RESULT-49323.md added: 92 lines, md5 3ffb77a6ad6ed744a198cfdfcf546f10 (four-item record: driver push, package refresh, read_dir surface, quadratic perf fix; RESULT-49029.md unchanged)
- driver branches on sarust remote: rust2asm-argv-fs-stdin d4f72c89c7f15b487de69ec12dc249177153ad04, rust2asm-read-dir 95e64d8d005e523b1957c9e660e04ce152233f6c (ls-remote verified)
- current readings per RESULT-49323.md: GNU grep -F MATCH 15/15 + recursive 9/9; 100MB -c 13-20s (was 100KB >120s timeout); eight-grid formal verify not re-run, -i still unsupported rc2
- excluded as before: corpus big.txt/perf corpora, binaries, *.o, caches

## refresh3 (muse 49416)
refreshed: 2026-12-12 12:21:35 CST on 25027, source dir /media/vdb/ruili/sagrep-rsa
- sagrep.rsa replaced with -i ASCII-fold version: 755 lines, md5 faa37b6d7e19d16994a0fb59234d5fe6
- sagrep.sla replaced with emitted SLA: 794 lines, md5 912eb719c847d9b9c304bf72555ec5f0
- RESULT-49416.md added: 119 lines, md5 67b3143219eda24f2374a3270ac45cc0 (split view accepted; read_dir host-authority gate sci read-dir-gate-49416 ac1fac191b6723c95d03ab070febf921e97edffa; -i folding via rust2asm-ascii-lower-49416 e960ef3f80aa2f7fbc6f15c52101e1d8a82ec5c6)
- current readings per RESULT-49416.md: GNU grep -F MATCH 15/15 + recursive 9/9 + -i 13/15 (2 registered DIFF: binary diagnostic channel, non-ASCII fold); read_dir gate probe 30 PASS, fs-mutation regression 142 PASS
- excluded as before: corpora, binaries, *.o, caches

## refresh4 (muse 49482)
refreshed: 2026-12-12 13:05:26 CST on 25027, source dir /media/vdb/ruili/sagrep-rsa
- sagrep.rsa replaced with prefix/hidden-fix version: 863 lines, md5 8dd3c8dc3d944120662a467126fe8085 (-r default operand drops ./ prefix per GNU, explicit . keeps it; trailing-slash entry paths normalized; --files skips hidden files/dirs per rg, -r keeps hidden)
- sagrep.sla replaced with emitted SLA: 891 lines, md5 37c80847f1f5025244da213196c3fc37
- RESULT-49482.md added: 129 lines, md5 3d995c68a497e75cd6005bb70fe804ce (prefix/hidden fix record + formal eight-grid re-run)
- current readings per RESULT-49482.md: GNU grep -F MATCH 15/15 + recursive 9/9 + -i 13/15 (2 registered DIFF) + prefix 14/14; rg --files 9/9 (sorted sets); eight-grid 7/8 within 30s single-run timeout (-i 100MB timeout), ratios vs rg 15.62x-347.83x, not faster than rg
- excluded as before: corpora, binaries, *.o, caches

## refresh5 (muse 49557)
refreshed: 2026-12-12 13:48:37 CST on 25027, source dir /media/vdb/ruili/sagrep-rsa
- sagrep.rsa unchanged: 863 lines, md5 8dd3c8dc3d944120662a467126fe8085
- sagrep.sla replaced with emitted SLA from rust2asm-perf-49557 f33845d36864d29ea7e9a96163d5a538df3be4a1 (byte-scan rsa_str_index_of helper for contains/split): 934 lines, md5 5d0f902a541aae5389ef4d1ae62270a3
- RESULT-49557.md added: 153 lines, md5 9b3af370ee9e83664ac1ef074bd219a7 (perf root-cause record: no quadratic term, linear large constant from sa_string_index_of extern; frontend byte-scan helper fix)
- driver branch on sarust remote: rust2asm-perf-49557 f33845d36864d29ea7e9a96163d5a538df3be4a1 (ls-remote verified); lib 538/538
- current readings per RESULT-49557.md: match15 15/15 + recursive 9/9 + -i 13/15 (2 registered DIFF) + prefix 14/14 + --files 9/9; -i 100MB output 9.605s within 30s (rg 0.375s, 25.6x), plain 100MB -c 3.029s, plain output 8.356s; still slower than rg
- excluded as before: corpora, binaries, *.o, caches

## refresh6 (muse 49623)
refreshed: 2026-12-12 14:49:59 CST on 25027, source dir /media/vdb/ruili/sagrep-rsa
- sagrep.rsa replaced (batch output via BufWriter): 883 lines, md5 4a060abee6306ae481512cb081382e00
- sagrep.sla replaced with emitted SLA from rust2asm-batch-output-49623 3059626728a96b40d5600cf346a4481924473e5e (BufWriter/write!/writeln!/flush surface): 1034 lines, md5 c1b02e8d9673bce095d859438d92f036
- RESULT-49623.md added: 161 lines, md5 af823162b7c43551c1c24dfdc07f61c5 (batch-output surface record: push_str accumulation is quadratic, per-line println double-format, SLA fmt integer ~14us/call; BufWriter piece-wise append fix)
- driver branch on sarust remote: rust2asm-batch-output-49623 3059626728a96b40d5600cf346a4481924473e5e (ls-remote verified); lib 543/543
- current readings per RESULT-49623.md: match15 15/15 + recursive 9/9 + -i 13/15 (2 registered DIFF) + prefix 14/14 + --files 8/8 + nonexistent rc2; 100MB plain output 3.903s (rg 0.220s, 17.7x), -i output 6.139s (rg 0.368s, 16.7x), plain -n 3.782s (rg 0.368s, 10.3x); still slower than rg
- excluded as before: corpora, binaries, *.o, caches

## refresh7 (muse 49710)
refreshed: 2026-12-12 15:50:45 CST on 25027, source dir /media/vdb/ruili/sagrep-rsa
- sagrep.rsa unchanged (scan-kernel work is frontend-only): 883 lines, md5 4a060abee6306ae481512cb081382e00
- sagrep.sla replaced with emitted SLA from rust2asm-scan-49710 425b314174a7aaa6809f0bea58d02e4a3cf12989 (SWAR index_of, zero-copy fs read, SWAR ascii fold, streaming for-split, word-copy BufWriter append): 1183 lines, md5 5cf65a4c61df005c60f09debcbd05585
- RESULT-49710.md added: 138 lines, md5 f1f7b7944e6793e0d24b5c9bc5d68bf6 (scan-kernel record: 32MB stage decomposition, four frontend lowering reroutes, no subset change)
- driver branch on sarust remote: rust2asm-scan-49710 425b314174a7aaa6809f0bea58d02e4a3cf12989 (ls-remote verified); lib 544/544
- current readings per RESULT-49710.md: match15 15/15 + recursive 9/9 + -i 13/15 (2 registered DIFF) + prefix 14/14 + --files 8/8; 100MB plain output 2.639s (rg 0.215s, 12.3x), -i output 3.428s (rg 0.366s, 9.4x), plain -n 3.025s (rg 0.317s, 9.5x), same-round min of 5 under load 7.3-8.5; still slower than rg
- excluded as before: corpora, binaries, *.o, caches

## refresh8 (muse 49831)
refreshed: 2026-12-12 16:33:27 CST on 25027, source dir /media/vdb/ruili/sagrep-rsa
- sagrep.rsa replaced (scan_folded single-pass rewrite): 863 lines, md5 aabbd1d5477905205c2bbf422811e4d0
- sagrep.sla replaced with emitted SLA from rust2asm-stdin-i-49831 130554622230b52bf1720b925b965d02f0db3b15 (stdin bulk direct-read, string slice surface &s[lo..hi], usize->u64): 1196 lines, md5 e827ffbba8bb1f59c246d42336a95862
- RESULT-49831.md added: 127 lines, md5 fe28db32f19dcbe76f602962819ec7f3 (stdin bulk + -i single-pass record)
- driver branch on sarust remote: rust2asm-stdin-i-49831 130554622230b52bf1720b925b965d02f0db3b15 (ls-remote verified); lib 546/546
- current readings per RESULT-49831.md: match15 15/15 + recursive 9/9 + -i 13/15 (2 registered DIFF) + prefix 14/14 + --files 8/8 + stdin专项 18/18 vs base; 100MB plain output 2.638s (rg 0.215s, 12.3x), -i output 3.245s (rg 0.366s, 8.9x), stdin -i output 3.435s (rg 0.316s, 10.9x), stdin plain -c 1.624s (rg 0.166s, 9.8x), same-round min of 5 under load 9.8-11.7; still slower than rg
- excluded as before: corpora, binaries, *.o, caches

## refresh9 (muse 49885)
refreshed: 2026-12-12 17:09:21 CST on 25027, source dir /media/vdb/ruili/sagrep-rsa
- sagrep.rsa replaced (line_matches inlined): 858 lines, md5 48f639c7fffd52ae739ea2447e3a949a
- sagrep.sla replaced with emitted SLA from rust2asm-memchr-49885 e98f08315813232cd4e831d7a7a11a6572bbf355 (memchr batch helper, hoisted inline split scan, lean contains): 1494 lines, md5 06d42c1f5e382a70ce78417641edcc9e
- RESULT-49885.md added: 151 lines, md5 413319f71df16afcfc906b979ea60508 (memchr batch surface record)
- driver branch on sarust remote: rust2asm-memchr-49885 e98f08315813232cd4e831d7a7a11a6572bbf355 (ls-remote verified); lib 547/547
- current readings per RESULT-49885.md: match15 15/15 + recursive 9/9 + -i 13/15 (2 registered DIFF) + prefix 14/14 + --files 8/8 + stdin 18/18 vs base + edge 105/105 vs base; 100MB plain output 2.526s (rg 0.217s, 11.6x), -i output 3.025s (rg 0.366s, 8.3x), plain -c 1.219s (rg 0.165s, 7.4x), stdin plain output 2.387s (rg 0.216s, 11.0x), same-round min of 5 under load 12.1-11.1; still slower than rg
- excluded as before: corpora, binaries, *.o, caches

## refresh10 (muse 49926)
refreshed: 2026-12-12 18:17:27 CST on 25027, source dir /media/vdb/ruili/sagrep-rsa
- sagrep.rsa replaced (scan/scan_folded split -> split_terminator): 860 lines, md5 880e3f1eb8a5d894770247ac9114932c
- sagrep.sla replaced with emitted SLA from rust2asm-fused-split-contains-49926 d23dea9a829e7b43e7b44c2397befb8af9578148 (split_terminator surface + fused split+contains native form): 1611 lines, md5 f20580629f0456f0dffead79d76ed840
- RESULT-49926.md added: 111 lines, md5 2e3ad15a81ab1a7e4bc4e72b7c4acb5f (fused split+contains record)
- driver branch on sarust remote: rust2asm-fused-split-contains-49926 d23dea9a829e7b43e7b44c2397befb8af9578148 (ls-remote verified); lib 555/555
- current readings per RESULT-49926.md: match15 15/15 + recursive 9/9 + -i 13/15 (2 registered DIFF) + prefix 14/14 + --files 8/8 + stdin 18/18 vs base + edge 105/105 vs base; 100MB plain output 2.125s (rg 0.266s, 8.0x), -i output 3.488s (rg 0.616s, 5.7x), plain -c 0.970s (rg 0.321s, 3.0x), same-round min of 5 under load 10.4-11.5; still slower than rg
- excluded as before: corpora, binaries, *.o, caches

## refresh11 (muse 50061)
refreshed: 2026-12-12 19:00:12 CST on 25027, source dir /media/vdb/ruili/sagrep-rsa
- sagrep.rsa replaced (-c/-l skip binary whole-text scan): 864 lines, md5 77a86552ff0926f17d7bf2ee73358327
- sagrep.sla replaced with emitted SLA from rust2asm-i-fold-output-50061 34e784d5004d6982fdc67d485c57d994c8956670 (writeln newline folded into last piece, no empty sentinel, no range-slice guard, fused hit scan bounded): 1631 lines, md5 4a27b9626605fd35741214723fed1317
- RESULT-50061.md added: 126 lines, md5 648f4d74b1e408cacbd8e87e84c1375d (-i fold/output record)
- driver branch on sarust remote: rust2asm-i-fold-output-50061 34e784d5004d6982fdc67d485c57d994c8956670 (ls-remote verified); lib 557/557
- current readings per RESULT-50061.md: match15 15/15 + recursive 9/9 + -i 13/15 (2 registered DIFF) + prefix 14/14 + --files 8/8 + stdin 18/18 vs base + edge 105/105 vs base; 100MB plain output 1.270s (rg 0.217s, 5.9x), -i output 1.831s (rg 0.368s, 5.0x), plain -c 0.868s (rg 0.165s, 5.3x), -i -c 1.069s (rg 0.365s, 2.9x), plain -n 1.930s (rg 0.316s, 6.1x), same-round round-robin min of 5 under load 7.4-11.8; 100MB no-match plain -c 0.919s (base >180s timeout, fused-scan bound fix); still slower than rg
- excluded as before: corpora, binaries, *.o, caches

## refresh12 (muse 50125)
refreshed: 2026-12-12 19:45:10 CST on 25027, source dir /media/vdb/ruili/sagrep-rsa
- sagrep.rsa unchanged: 864 lines, md5 77a86552ff0926f17d7bf2ee73358327
- sagrep.sla replaced with emitted SLA from rust2asm-c-scan-50125 4e1202273b30659904f44501e1cd95a6959e6adb (single-needle fused hit scan merged into memchr pass, inline part view): 1627 lines, md5 80bf16c94aa0f9f5377d16548a9c665d
- RESULT-50125.md added: 118 lines, md5 99ad2870565ea82123cf03a964488a43 (-c scan record; read-in is the largest -c term, in sci runtime, registered)
- driver branch on sarust remote: rust2asm-c-scan-50125 4e1202273b30659904f44501e1cd95a6959e6adb (ls-remote verified); lib 558/558
- current readings per RESULT-50125.md: match15 15/15 + recursive 9/9 + -i 13/15 (2 registered DIFF) + prefix 14/14 + --files 8/8 + stdin 18/18 vs base + edge 105/105 vs base + corner 1080/1080 vs base; 100MB plain -c 0.866s (rg 0.165s, 5.2x), -i -c 1.019s (rg 0.316s, 3.2x), plain output 1.421s (rg 0.216s, 6.6x), -i output 1.974s (rg 0.367s, 5.4x), plain -n 2.076s (rg 0.370s, 5.6x), no-match plain -c 0.847s, same-round round-robin min of 5 under load 13.7-12.5; still slower than rg
- excluded as before: corpora, binaries, *.o, caches

## refresh13 (muse 51062)
refreshed: 2026-12-13 09:23:37 CST on 25027, source dir /media/vdb/ruili/sagrep-rsa
- sagrep.rsa unchanged: 864 lines, md5 77a86552ff0926f17d7bf2ee73358327
- sagrep.sla replaced with emitted SLA from rust2asm-startout-51062 8e196990254ac7deabb09af1cca179e7ad64ce95 (lazy tiered BufWriter buffer + println statement scratch assembly; includes 50531 word-sized BufWriter 9c9725e): 1785 lines, md5 b65f0c8ce1f36bb82c67b0126884b529
- RESULT-51062.md added: 111 lines, md5 073d0f352cdca432b5540717ee390c27 (startup/output wall record: BufWriter eager 8KB alloc + per-piece println writes; lazy tiered growth + statement scratch fix)
- driver branch on sarust remote: rust2asm-startout-51062 8e196990254ac7deabb09af1cca179e7ad64ce95 (ls-remote verified); lib 560/560
- current readings per RESULT-51062.md: sagrep base vs new full-chain matrix 25/25 MATCH (stdout+stderr+rc byte-identical); unit probes p_bufnew 0.066->0.008s, p_bufsmall 0.114->0.032s, p_printc 0.064->0.032s; sagrep -r plain/-c tree5000 0.215->0.165s (-23%), --files tree5000 med 0.116->0.067s, high100 plain/-c/-l neutral under load; still slower than rg
- excluded as before: corpora, binaries, *.o, caches
