import pathlib, sys
root = pathlib.Path("/media/vdb/sa_all/sarust/rust2asm/src")
lower = root / "lower.rs"
s = lower.read_text()

def rep(old, new, cnt=1):
    global s
    assert s.count(old) >= cnt, f"not found: {old[:120]}"
    s = s.replace(old, new, cnt)

# 1. module docs
rep("""//! builtin `println!` / `format!` forms, `std::env::args().count()` and
//! `std::process::exit()` as hand-lowered builtins;""",
"""//! builtin `println!` / `format!` forms, `std::env::args().count()` /
//! `.collect()`, `std::fs::read_to_string()` / `std::fs::read()` and
//! `std::io::read_to_string(std::io::stdin())` (muse 49029: the argv /
//! fs / stdin input surfaces, hand-lowered to helpers over the
//! existing sla_std wrap env/fs/io surfaces; the error payload is the
//! sa_std i32 code, not `io::Error`, which has no subset form yet) and
//! `std::process::exit()` as hand-lowered builtins;""")

# 2. helpers after ARGS_COUNT_HELPER
helpers = r'''
/// Hand-lowered `std::env::args().collect()` helper (muse 49029):
/// parses the `sla_env_args_json()` JSON array of strings into owned
/// `Vec<Str>` parts (same JSON-escape handling as the probe49029
/// p8_argv probe: \" \\ \/ \n \t \r \b \f \uXXXX incl. surrogate
/// pairs, any other escaped rune verbatim). Known SLA-side gap: an
/// empty-string argument is dropped by `sa_env_args_json` itself
/// (probed: p1_argv hello "" x -> ["./p1_argv","hello","x"]), so
/// `.collect()` cannot see it; `.count()` (sla_env_argc) is exact.
/// Needs wrap/env + str + string.sa + fmt (`format("")` empty view).
const ARGS_COLLECT_HELPER: &str = r#"fn rsa_args_collect() -> Vec<Str> {
    let buf = sla_env_args_json();
    let n = sla_env_buffer_len(buf);
    let owner = EnvBuffer { raw: buf };
    let view = sla_env_buffer_data(&owner);
    let bytes: Vec<u8> = Vec::new();
    let i: u64 = 0;
    while i < n {
        bytes.push(view[i]);
        i = i + 1;
    }
    let json = str_from_bytes_v(bytes);
    let args: Vec<Str> = Vec::new();
    let j: u64 = 0;
    let jn = str_len(json);
    while j < jn {
        let st = str_rune_step(json, j);
        if st.r == 34 {
            let __e0 = format("");
            let cur: Str = Str { ptr: STR_PTR(__e0) as u64, len: STR_LEN(__e0) };
            j = j + st.w;
            let done: u64 = 0;
            while done == 0 {
                if j >= jn {
                    done = 1;
                } else {
                    let st2 = str_rune_step(json, j);
                    if st2.r == 92 {
                        j = j + st2.w;
                        let st3 = str_rune_step(json, j);
                        if st3.r == 110 {
                            cur = str_concat(cur, str_from_rune(10));
                            j = j + st3.w;
                        } else if st3.r == 116 {
                            cur = str_concat(cur, str_from_rune(9));
                            j = j + st3.w;
                        } else if st3.r == 114 {
                            cur = str_concat(cur, str_from_rune(13));
                            j = j + st3.w;
                        } else if st3.r == 98 {
                            cur = str_concat(cur, str_from_rune(8));
                            j = j + st3.w;
                        } else if st3.r == 102 {
                            cur = str_concat(cur, str_from_rune(12));
                            j = j + st3.w;
                        } else if st3.r == 117 {
                            j = j + st3.w;
                            let cp: i32 = 0;
                            let k: u64 = 0;
                            while k < 4 {
                                let sth = str_rune_step(json, j);
                                let d: i32 = 0;
                                if sth.r >= 48 && sth.r <= 57 {
                                    d = sth.r - 48;
                                } else if sth.r >= 97 && sth.r <= 102 {
                                    d = sth.r - 87;
                                } else if sth.r >= 65 && sth.r <= 70 {
                                    d = sth.r - 55;
                                };
                                cp = cp * 16 + d;
                                j = j + sth.w;
                                k = k + 1;
                            }
                            if cp >= 55296 && cp <= 56319 {
                                if j + 1 < jn {
                                    let s1 = str_rune_step(json, j);
                                    if s1.r == 92 {
                                        let s2 = str_rune_step(json, j + 1);
                                        if s2.r == 117 {
                                            j = j + 2;
                                            let lo: i32 = 0;
                                            let k2: u64 = 0;
                                            while k2 < 4 {
                                                let sth2 = str_rune_step(json, j);
                                                let d2: i32 = 0;
                                                if sth2.r >= 48 && sth2.r <= 57 {
                                                    d2 = sth2.r - 48;
                                                } else if sth2.r >= 97 && sth2.r <= 102 {
                                                    d2 = sth2.r - 87;
                                                } else if sth2.r >= 65 && sth2.r <= 70 {
                                                    d2 = sth2.r - 55;
                                                };
                                                lo = lo * 16 + d2;
                                                j = j + sth2.w;
                                                k2 = k2 + 1;
                                            }
                                            if lo >= 56320 && lo <= 57343 {
                                                cp = 65536 + (cp - 55296) * 1024 + (lo - 56320);
                                            };
                                        };
                                    };
                                };
                            };
                            cur = str_concat(cur, str_from_rune(cp));
                        } else {
                            cur = str_concat(cur, str_from_rune(st3.r));
                            j = j + st3.w;
                        };
                    } else if st2.r == 34 {
                        j = j + st2.w;
                        done = 1;
                    } else {
                        cur = str_concat(cur, str_from_rune(st2.r));
                        j = j + st2.w;
                    };
                };
            }
            args.push(cur);
        } else {
            j = j + st.w;
        };
    }
    return args;
}
"#;

/// Hand-lowered `std::fs::read_to_string(path)` helper (muse 49029):
/// the wrap/fs `sla_fs_read_to_string` buffer copied byte-wise into
/// an owned Str (probe49029 p2_fs / p7b_fscap: 31B and 3MB files,
/// missing file -> Err(3)). The 1GB cap is the wrap surface's
/// max_bytes argument; a larger file is an Err, never a truncation.
/// Err payload is the sa_std i32 code (io::Error has no subset form).
const FS_READ_HELPER: &str = r#"fn rsa_fs_read_to_string(path: Str) -> Result<Str, i32> {
    let r = sla_fs_read_to_string(path.ptr as ptr, path.len, 1000000000);
    match r {
        Ok(b) => {
            let owner = FsReadBuffer { raw: b.raw };
            let view = sla_fs_read_buffer_data(&owner);
            let n = sla_fs_read_buffer_len(b.raw);
            let bytes: Vec<u8> = Vec::new();
            let i: u64 = 0;
            while i < n {
                bytes.push(view[i]);
                i = i + 1;
            }
            return Ok(str_from_bytes_v(bytes));
        },
        Err(e) => {
            return Err(e);
        },
    };
}
"#;

/// Hand-lowered `std::fs::read(path)` helper (muse 49029): same
/// wrap/fs buffer, copied into an owned `Vec<u8>` (binary-safe;
/// read_to_string is the text form). Same cap and Err convention.
const FS_READ_BYTES_HELPER: &str = r#"fn rsa_fs_read_bytes(path: Str) -> Result<Vec<u8>, i32> {
    let r = sla_fs_read_file(path.ptr as ptr, path.len, 1000000000);
    match r {
        Ok(b) => {
            let owner = FsReadBuffer { raw: b.raw };
            let view = sla_fs_read_buffer_data(&owner);
            let n = sla_fs_read_buffer_len(b.raw);
            let bytes: Vec<u8> = Vec::new();
            let i: u64 = 0;
            while i < n {
                bytes.push(view[i]);
                i = i + 1;
            }
            return Ok(bytes);
        },
        Err(e) => {
            return Err(e);
        },
    };
}
"#;

/// Hand-lowered `std::io::read_to_string(std::io::stdin())` helper
/// (muse 49029): wrap/io `sla_io_read` loop over the stdin handle
/// until EOF (rd == 0), bytes copied into an owned Str (probe49029
/// p3c_stdin / p9_stdin). Err payload is the sa_std i32 code.
const STDIN_READ_HELPER: &str = r#"fn rsa_stdin_read_to_string() -> Result<Str, i32> {
    let h = sla_io_stdin();
    let all: Vec<u8> = Vec::new();
    let buf = [0u8; 4096];
    let err: i32 = 0;
    let done: u64 = 0;
    while done == 0 {
        let rd: u64 = 0;
        let rc = sla_io_read(h, &buf[0], 4096, &rd);
        if rc != 0 {
            err = rc;
            done = 1;
        } else if rd == 0 {
            done = 1;
        } else {
            let i: u64 = 0;
            while i < rd {
                all.push(buf[i]);
                i = i + 1;
            }
        };
    }
    if err != 0 {
        return Err(err);
    };
    return Ok(str_from_bytes_v(all));
}
"#;
'''
rep('''const ARGS_COUNT_HELPER: &str = r#"fn rsa_args_count() -> u64 {
    return sla_env_argc();
}
"#;''',
'''const ARGS_COUNT_HELPER: &str = r#"fn rsa_args_count() -> u64 {
    return sla_env_argc();
}
"#;''' + helpers)

# 3. Cx flags
rep("""    uses_format: bool,
    uses_args: bool,""",
"""    uses_format: bool,
    uses_args: bool,
    /// muse 49029: `std::env::args().collect()` -> `rsa_args_collect`
    /// (wrap/env import + ARGS_COLLECT_HELPER).
    uses_args_collect: bool,
    /// muse 49029: `std::fs::read_to_string(..)` -> wrap/fs import +
    /// FS_READ_HELPER.
    uses_fs_read: bool,
    /// muse 49029: `std::fs::read(..)` -> wrap/fs import +
    /// FS_READ_BYTES_HELPER.
    uses_fs_read_bytes: bool,
    /// muse 49029: `std::io::read_to_string(std::io::stdin())` ->
    /// wrap/io import + STDIN_READ_HELPER.
    uses_stdin_read: bool,""")
rep("""            uses_format: false,
            uses_args: false,""",
"""            uses_format: false,
            uses_args: false,
            uses_args_collect: false,
            uses_fs_read: false,
            uses_fs_read_bytes: false,
            uses_stdin_read: false,""")

# 4. imports + helper emission
rep("""    if cx.uses_args {
        out.push_str("@import \\"sla_std/wrap/env.sla\\"\\n");
    }""",
"""    if cx.uses_args || cx.uses_args_collect {
        out.push_str("@import \\"sla_std/wrap/env.sla\\"\\n");
    }
    if cx.uses_fs_read || cx.uses_fs_read_bytes {
        out.push_str("@import \\"sla_std/wrap/fs.sla\\"\\n");
    }
    if cx.uses_stdin_read {
        out.push_str("@import \\"sla_std/wrap/io.sla\\"\\n");
    }""")
rep("""    if cx.uses_print || cx.uses_args || cx.uses_format || cx.uses_option || cx.uses_result""",
"""    if cx.uses_print || cx.uses_args || cx.uses_args_collect || cx.uses_fs_read
        || cx.uses_fs_read_bytes || cx.uses_stdin_read
        || cx.uses_format || cx.uses_option || cx.uses_result""")
rep("""    if cx.uses_args {
        out.push_str(ARGS_COUNT_HELPER);
        out.push('\\n');
    }""",
"""    if cx.uses_args {
        out.push_str(ARGS_COUNT_HELPER);
        out.push('\\n');
    }
    if cx.uses_args_collect {
        out.push_str(ARGS_COLLECT_HELPER);
        out.push('\\n');
    }
    if cx.uses_fs_read {
        out.push_str(FS_READ_HELPER);
        out.push('\\n');
    }
    if cx.uses_fs_read_bytes {
        out.push_str(FS_READ_BYTES_HELPER);
        out.push('\\n');
    }
    if cx.uses_stdin_read {
        out.push_str(STDIN_READ_HELPER);
        out.push('\\n');
    }""")

# 5. scan: method collect on args()
rep("""                if name == "count" && args.is_empty() {
                    if let Expr::Call { func, args: cargs, .. } = recv.as_ref() {
                        if let Expr::Path(p) = func.as_ref() {
                            if p == "std::env::args" && cargs.is_empty() {
                                self.uses_args = true;
                            }
                        }
                    }
                }""",
"""                if (name == "count" || name == "collect") && args.is_empty() {
                    if let Expr::Call { func, args: cargs, .. } = recv.as_ref() {
                        if let Expr::Path(p) = func.as_ref() {
                            if p == "std::env::args" && cargs.is_empty() {
                                if name == "count" {
                                    self.uses_args = true;
                                } else {
                                    // muse 49029: the collect helper
                                    // needs wrap/env, str.sla
                                    // (str_from_bytes_v/str_concat/
                                    // str_rune_step), string.sa
                                    // (STR_PTR/STR_LEN), fmt
                                    // (format("")) and Vec.
                                    self.uses_args_collect = true;
                                    self.uses_str = true;
                                    self.uses_str_view = true;
                                    self.uses_format = true;
                                    self.uses_print = true;
                                    self.uses_vec = true;
                                }
                            }
                        }
                    }
                }""")

# 5b. scan: fs/io calls
rep("""                        "String::from" => {
                            self.uses_format = true;
                            self.uses_str = true;
                        }
                        _ => {}""",
"""                        "String::from" => {
                            self.uses_format = true;
                            self.uses_str = true;
                        }
                        // muse 49029: fs/stdin read helpers need
                        // str.sla (str_from_bytes_v), string.sa
                        // (STR_PTR/STR_LEN for the path view), Vec
                        // (byte copy) and the Result constructors.
                        "std::fs::read_to_string" => {
                            self.uses_fs_read = true;
                            self.uses_result = true;
                            self.uses_str = true;
                            self.uses_str_view = true;
                            self.uses_vec = true;
                        }
                        "std::fs::read" => {
                            self.uses_fs_read_bytes = true;
                            self.uses_result = true;
                            self.uses_str = true;
                            self.uses_str_view = true;
                            self.uses_vec = true;
                        }
                        "std::io::read_to_string" => {
                            self.uses_stdin_read = true;
                            self.uses_result = true;
                            self.uses_str = true;
                            self.uses_str_view = true;
                            self.uses_vec = true;
                        }
                        _ => {}""")

# 6. expr_str_kind: Try of fs/stdin read
rep("""        Expr::Cast(_, ty) => {
            if ty_is_str(ty) {
                Some(StrKind::Str)
            } else {
                None
            }
        }""",
"""        Expr::Cast(_, ty) => {
            if ty_is_str(ty) {
                Some(StrKind::Str)
            } else {
                None
            }
        }
        // muse 49029: `std::fs::read_to_string(..)?` /
        // `std::io::read_to_string(std::io::stdin())?` yield the
        // helper's Str payload, so a let-init from one proves Str
        // (an invalid call shape is rejected by the lowering
        // itself, so no kind escapes — same as String::from).
        Expr::Try(inner) => match inner.as_ref() {
            Expr::Call { func, .. } => match func.as_ref() {
                Expr::Path(p)
                    if p == "std::fs::read_to_string" || p == "std::io::read_to_string" =>
                {
                    Some(StrKind::Str)
                }
                _ => None,
            },
            _ => None,
        },""")

# 7. lower_expr Call arms: fs/io/stdin/args message
rep("""            Expr::Path(p) if p == "std::env::args" => Err(RsaError::lower(format!(
                "in fn '{fname}': std::env::args() has no value form in v1; use .count()"
            ))),""",
"""            Expr::Path(p) if p == "std::env::args" => Err(RsaError::lower(format!(
                "in fn '{fname}': std::env::args() has no bare value form in v1; use .count() or .collect() (muse 49029)"
            ))),
            // muse 49029: fs read surfaces. The path must be a
            // proven string (literal / &str / &String / String
            // local); the helper takes its Str view. Result payload
            // is String (Str) or Vec<u8>; Err is the sa_std i32
            // code (io::Error has no subset form yet).
            Expr::Path(p) if p == "std::fs::read_to_string" || p == "std::fs::read" => {
                if args.len() != 1 {
                    return Err(RsaError::lower(format!(
                        "in fn '{fname}': `{p}()` takes exactly one path argument"
                    )));
                }
                let arg = &args[0];
                let kind = match expr_str_kind(arg, local_strs, cur, cx) {
                    Some(k) => k,
                    None => {
                        return Err(RsaError::lower(format!(
                            "in fn '{fname}': `{p}()` path has no proven string type (pass a string literal, a `&str` value, `&s`, or a String local)"
                        )));
                    }
                };
                let view = str_view_expr(
                    arg, kind, p, in_main, fname, ret_ty, cur, locals, local_strs, cx,
                )?;
                let helper = if p == "std::fs::read_to_string" {
                    "rsa_fs_read_to_string"
                } else {
                    "rsa_fs_read_bytes"
                };
                Ok(format!("{helper}({view})"))
            }
            // muse 49029: stdin read surface, native form
            // `std::io::read_to_string(std::io::stdin())` only; the
            // `stdin().read_to_string(&mut buf)` trait form and a
            // bare `std::io::stdin()` value are loud rejections
            // naming the supported form, not silent gaps.
            Expr::Path(p) if p == "std::io::read_to_string" => {
                let is_stdin = matches!(
                    args.as_slice(),
                    [Expr::Call { func, args: iargs, .. }]
                        if iargs.is_empty()
                            && matches!(func.as_ref(), Expr::Path(q) if q == "std::io::stdin")
                );
                if !is_stdin {
                    return Err(RsaError::lower(format!(
                        "in fn '{fname}': `std::io::read_to_string()` in v1 takes exactly `std::io::stdin()` (muse 49029)"
                    )));
                }
                Ok("rsa_stdin_read_to_string()".to_string())
            }
            Expr::Path(p) if p == "std::io::stdin" => Err(RsaError::lower(format!(
                "in fn '{fname}': std::io::stdin() has no bare value form in v1; use std::io::read_to_string(std::io::stdin()) (muse 49029)"
            ))),""")

# 8. MethodCall: collect on args() + loud other args methods.
# Insert before the split-collect arm.
rep("""            // D-IMPL-4 (muse 42833): `.collect()` only lowers on a
            // `.split()` receiver, to the desugar helper (d2 shape);
            // any other receiver falls through to the M3 whitelist
            // rejection below (same message as the m2/m3 evidence).
            if name == "collect" {""",
"""            // muse 49029: `std::env::args().collect()` lowers to
            // the JSON-parsing helper (Vec<String> == Vec<Str>).
            // Any other method on an args() receiver is a loud
            // rejection naming the two supported forms.
            if let Expr::Call { func, args: cargs, .. } = recv.as_ref() {
                if let Expr::Path(p) = func.as_ref() {
                    if p == "std::env::args" && cargs.is_empty() && name != "count" {
                        if name == "collect" && args.is_empty() {
                            return Ok("rsa_args_collect()".to_string());
                        }
                        return Err(RsaError::lower(format!(
                            "in fn '{fname}': std::env::args().{name}() is not in v1; use .count() or .collect() (muse 49029)"
                        )));
                    }
                }
            }
            // D-IMPL-4 (muse 42833): `.collect()` only lowers on a
            // `.split()` receiver, to the desugar helper (d2 shape);
            // any other receiver falls through to the M3 whitelist
            // rejection below (same message as the m2/m3 evidence).
            if name == "collect" {""")

lower.write_text(s)
print("lower.rs patched")

# typeck.rs
tc = root / "typeck.rs"; t = tc.read_text()
def rept(old, new):
    global t
    assert old in t, f"typeck not found: {old[:100]}"
    t = t.replace(old, new, 1)

rept("""                let segs: Vec<&str> = p.split("::").collect();
                if segs.len() == 2 {
                    match (segs[0], segs[1]) {
                        ("String", "from") | ("String", "new") => return Ty::String,
                        ("Vec", "new") => return Ty::Vec(Box::new(Ty::Unknown)),
                        _ => {}
                    }
                }
                Ty::Unknown""",
"""                let segs: Vec<&str> = p.split("::").collect();
                if segs.len() == 2 {
                    match (segs[0], segs[1]) {
                        ("String", "from") | ("String", "new") => return Ty::String,
                        ("Vec", "new") => return Ty::Vec(Box::new(Ty::Unknown)),
                        _ => {}
                    }
                }
                // muse 49029: fs/stdin read surfaces; Err payload
                // is the sa_std i32 code (io::Error has no subset
                // form yet).
                match p.as_str() {
                    "std::fs::read_to_string" | "std::io::read_to_string" => {
                        return Ty::Result(Box::new(Ty::String), Box::new(Ty::Int("i32")))
                    }
                    "std::fs::read" => {
                        return Ty::Result(
                            Box::new(Ty::Vec(Box::new(Ty::Int("u8")))),
                            Box::new(Ty::Int("i32")),
                        )
                    }
                    _ => {}
                }
                Ty::Unknown""")

rept("""            "collect" => {
                let rt = self.infer(recv);
                if matches!(rt, Ty::Iter) {""",
"""            "collect" => {
                // muse 49029: std::env::args().collect() is
                // Vec<String> (native Args item is String).
                if let Expr::Call { func, args: cargs, .. } = recv {
                    if cargs.is_empty() {
                        if let Expr::Path(p) = func.as_ref() {
                            if p == "std::env::args" {
                                return Ty::Vec(Box::new(Ty::String));
                            }
                        }
                    }
                }
                let rt = self.infer(recv);
                if matches!(rt, Ty::Iter) {""")
tc.write_text(t)
print("typeck.rs patched")

# moveck.rs
mv = root / "moveck.rs"; m = mv.read_text()
def repm(old, new):
    global m
    assert old in m, f"moveck not found: {old[:100]}"
    m = m.replace(old, new, 1)

repm("""                let segs: Vec<&str> = p.split("::").collect();
                if segs.len() == 2 {
                    match (segs[0], segs[1]) {
                        ("String", "from") | ("String", "new") => {
                            return Some("String".to_string())
                        }
                        ("Vec", "new") => return Some("Vec<_>".to_string()),
                        _ => {}
                    }
                }
                None""",
"""                let segs: Vec<&str> = p.split("::").collect();
                if segs.len() == 2 {
                    match (segs[0], segs[1]) {
                        ("String", "from") | ("String", "new") => {
                            return Some("String".to_string())
                        }
                        ("Vec", "new") => return Some("Vec<_>".to_string()),
                        _ => {}
                    }
                }
                // muse 49029: fs/stdin read surfaces (owned
                // payloads; Err is the sa_std i32 code).
                match p.as_str() {
                    "std::fs::read_to_string" | "std::io::read_to_string" => {
                        return Some("Result<String, i32>".to_string())
                    }
                    "std::fs::read" => return Some("Result<Vec<u8>, i32>".to_string()),
                    _ => {}
                }
                None""")

repm("""            "collect" => {
                let rt = self.infer(recv)?;
                if norm_ty(&rt) == ITER_TY {""",
"""            "collect" => {
                // muse 49029: args().collect() owns its Strings;
                // it is not a borrow of any place.
                if let Expr::Call { func, args: cargs, .. } = recv {
                    if cargs.is_empty() {
                        if let Expr::Path(p) = func.as_ref() {
                            if p == "std::env::args" {
                                return Some("Vec<String>".to_string());
                            }
                        }
                    }
                }
                let rt = self.infer(recv)?;
                if norm_ty(&rt) == ITER_TY {""")
mv.write_text(m)
print("moveck.rs patched")
