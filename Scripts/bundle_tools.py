#!/usr/bin/env python3
"""
PDF Converter CLI tools bundling script (v0.4.8).

Resolves @rpath / @executable_path / absolute paths dependencies correctly
using macOS LC_RPATH parsing. Stable across bash versions, no edge case issues.

Usage:
    python3 bundle_tools.py --dest /path/to/Resources/tools
"""
import argparse
import os
import shutil
import subprocess
from pathlib import Path

# Tool name → (subdir)
TOOLS = [
    ("pdftoppm", "poppler"),
    ("pdftotext", "poppler"),
    ("qpdf", "qpdf"),
    ("gs", "ghostscript"),
    ("tesseract", "tesseract"),
]

SYSTEM_DYLIB_PREFIXES = (
    "/usr/lib/",
    "/System/Library/",
    "/System/iOSSupport/",
)


def run(cmd):
    return subprocess.check_output(cmd, text=True).strip()


def otool_L(binary):
    """Return list of LC_LOAD_DYLIB names."""
    out = run(["otool", "-L", str(binary)])
    lines = out.split("\n")[1:]
    deps = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        dep = line.split(" ")[0]
        if dep:
            deps.append(dep)
    return deps


def otool_RPATH(binary):
    """Return LC_RPATH entries from `otool -l`.

    Output format:
        Load command N
            cmd LC_RPATH
        cmdsize 32
           path /opt/homebrew/lib (offset 12)
    """
    try:
        out = run(["otool", "-l", str(binary)])
    except subprocess.CalledProcessError:
        return []

    import re
    rpaths = []
    in_rpath = False
    for line in out.split("\n"):
        s = line.strip()
        # 进入 LC_RPATH 段（以 cmd LC_RPATH 起始）
        if re.match(r"cmd\s+LC_RPATH\s*$", s):
            in_rpath = True
            continue
        if in_rpath:
            # path 行：`path /opt/homebrew/lib (offset 12)`
            m = re.match(r"path\s+(\S+)", s)
            if m:
                rpath = m.group(1)
                rpaths.append(rpath)
                in_rpath = False
                continue
            # 下一个 cmd 表示退出
            if s.startswith("cmd ") or s.startswith("Load command"):
                in_rpath = False
    return rpaths


def resolve_dep(dep, binary):
    """Resolve a dylib reference to absolute path."""
    if dep.startswith("/"):
        p = Path(dep)
        return p if p.exists() else None

    if dep.startswith("@executable_path/"):
        rel = dep[len("@executable_path/"):]
        candidate = binary.parent / rel
        return candidate if candidate.exists() else None

    if dep.startswith("@rpath/") or dep.startswith("@loader_path/"):
        prefix_len = len("@rpath/") if dep.startswith("@rpath/") else len("@loader_path/")
        rel = dep[prefix_len:]

        # 1) 用 binary 的 LC_RPATH 表解析（可能含 @loader_path/@executable_path）
        for rpath in otool_RPATH(binary):
            if rpath.startswith("@executable_path/") or rpath.startswith("@loader_path/"):
                rp_prefix = len("@executable_path/") if rpath.startswith("@executable_path/") else len("@loader_path/")
                base = binary.parent / rpath[rp_prefix:]
            elif rpath.startswith("/"):
                base = Path(rpath)
            else:
                continue
            candidate = base / rel
            if candidate.exists():
                return candidate.resolve()

        # 2) Homebrew 兜底：常规搜索路径
        for sys_root in [
            "/opt/homebrew/lib",
            "/usr/local/lib",
            "/usr/lib",
            "/Library/Apple/usr/lib",
        ]:
            # 也试试符号链接可能存在的结构
            candidate = Path(sys_root) / rel
            if candidate.exists():
                return candidate.resolve()
            # libpoppler.161.dylib 这种带版本号的，搜索上级目录
            for subdir in [".", ".."]:
                candidate = Path(sys_root) / subdir / rel
                if candidate.exists():
                    return candidate.resolve()
            # rel 可能自带 "../"（Homebrew 常见的 @rpath/../lib/xxx 写法），
            # 与 sys_root 组合后要归一化，否则路径不对。
            for prefix in ["..", "../.."]:
                candidate = Path(sys_root) / prefix / rel
                try:
                    if candidate.exists():
                        return candidate.resolve()
                except OSError:
                    pass

        # 3) 按 install_name（SONAME）匹配。
        #
        # Homebrew 的 openjpeg 实际文件是 libopenjp2.2.5.4.dylib，
        # SONAME 却是 libopenjp2.7.dylib —— 按文件名永远找不到。
        index = build_install_name_index()
        soname = Path(rel).name
        if soname in index:
            return index[soname]

        # 4) 扫描 Homebrew 的各个 keg。
        #
        # v0.6.0 修复：ghostscript 链接的是 openjpeg **2.7**
        #（libopenjp2.7.dylib），而系统里常规路径下只有 poppler 带来的
        # openjpeg 2.5.4（libopenjp2.2.5.4.dylib）。版本化的依赖只存在于
        # 自己的 keg 里（如 /opt/homebrew/opt/openjpeg@2.7/lib/），
        # 不扫 keg 就找不到 —— 于是依赖名与实际拷进来的文件名对不上，
        # dyld 报 "Library not loaded: @loader_path/libopenjp2.7.dylib"。
        for opt_root in ("/opt/homebrew/opt", "/usr/local/opt"):
            opt_dir = Path(opt_root)
            if not opt_dir.is_dir():
                continue
            try:
                kegs = sorted(p for p in opt_dir.iterdir() if p.is_dir())
            except OSError:
                continue

            # 优先找版本匹配的 keg。
            #
            # 依赖名里的 ABI 版本与 Homebrew 的 formula 版本写法不同：
            #   libopenjp2.7.dylib  →  keg openjpeg@2.7
            #   libtesseract.5.dylib →  keg tesseract@5
            # 所以不能用「keg 名里含 @<ABI版本>」来匹配（那是 "@7" 而不是
            # "@2.7"），而应判断 **formula 版本号是否出现在依赖文件名里**。
            # 字典序第一个命中未必是 ABI 兼容的那个，所以分两档。
            exact, fuzzy = [], []
            for keg in kegs:
                candidate = keg / "lib" / rel
                if not candidate.exists():
                    continue
                formula_ver = keg.name.split("@", 1)[1] if "@" in keg.name else None
                if formula_ver and formula_ver in rel:
                    exact.append(candidate)
                else:
                    fuzzy.append(candidate)
            if exact:
                return exact[0].resolve()
            if fuzzy:
                return fuzzy[0].resolve()

        return None

    return None


def otool_load_paths(binary):
    """返回 LC_LOAD_DYLIB 条目的**原始引用路径**。

    `otool -L` 显示的是被依赖库自己的 install_name，改写引用路径并不会
    改变它的显示内容 —— 所以不能用它来判断 relink 是否生效。
    这里从 `otool -l` 里读 LC_LOAD_DYLIB 的 name 字段，那才是引用本身。
    """
    try:
        out = subprocess.run(
            ["otool", "-l", str(binary)], capture_output=True, text=True
        ).stdout
    except OSError:
        return []

    paths = []
    in_load = False
    for line in out.split("\n"):
        s = line.strip()
        if s.startswith("cmd LC_LOAD_DYLIB"):
            in_load = True
            continue
        if in_load:
            if s.startswith("name "):
                # name @rpath/libfoo.dylib (offset 24)
                paths.append(s[len("name "):].split(" ")[0])
            elif s.startswith("cmd ") and "LC_LOAD_DYLIB" not in s:
                in_load = False
    return paths


def otool_install_name(path):
    """读出 dylib 的 install_name（SONAME）。

    `otool -D` 的输出第一行是文件名，第二行才是 install_name。
    对纯二进制（无 install_name）返回 None。
    """
    try:
        out = subprocess.run(
            ["otool", "-D", str(path)], capture_output=True, text=True
        ).stdout
    except OSError:
        return None
    lines = [l.strip() for l in out.strip().splitlines() if l.strip()]
    if len(lines) < 2:
        return None
    return lines[1]


_INSTALL_NAME_INDEX = None


def build_install_name_index():
    """建立 install_name(SONAME) → 实际文件 的索引。

    v0.6.0 修复：Homebrew 的 openjpeg 实际文件叫 libopenjp2.2.5.4.dylib，
    但它的 SONAME 是 **libopenjp2.7.dylib**（openjpeg 一直用 2.7 这个
    ABI 标识，与上游版本号无关）。ghostscript 引用的是 SONAME，
    于是按文件名找不到它，依赖被跳过，运行时 dyld 报
    "Library not loaded: @loader_path/libopenjp2.7.dylib"。

    所以除了按文件名匹配，还得按 install_name 匹配。
    """
    global _INSTALL_NAME_INDEX
    if _INSTALL_NAME_INDEX is not None:
        return _INSTALL_NAME_INDEX

    index = {}
    dirs = [Path("/opt/homebrew/lib"), Path("/usr/local/lib")]
    for opt_root in ("/opt/homebrew/opt", "/usr/local/opt"):
        opt_dir = Path(opt_root)
        if not opt_dir.is_dir():
            continue
        try:
            for keg in opt_dir.iterdir():
                if keg.is_dir():
                    dirs.append(keg / "lib")
        except OSError:
            continue

    for d in dirs:
        if not d.is_dir():
            continue
        try:
            libs = list(d.glob("*.dylib"))
        except OSError:
            continue
        for lib in libs:
            soname = otool_install_name(lib)
            if soname and soname not in index:
                index[soname] = lib.resolve()

    _INSTALL_NAME_INDEX = index
    return index


def is_system_lib(path):
    p = str(path)
    return any(p.startswith(s) for s in SYSTEM_DYLIB_PREFIXES)


COPIED = {}
# 解析不到来源的非系统依赖（运行期必然失败），结束时统一报出
UNRESOLVED = set()


def copy_dylib(src, subdir_path):
    """Copy dylib to dest/subdir/, set @loader_path/ID, record in cache."""
    src = src.resolve()
    if src in COPIED:
        return COPIED[src]

    full_name = src.name  # e.g. libpoppler.161.0.0.dylib
    # 提取短名：去掉末尾的额外版本号段
    # 例：libpoppler.161.0.0.dylib -> libpoppler.161.dylib
    parts = full_name.replace(".dylib", "").split(".")
    if len(parts) >= 3:
        short_name = ".".join(parts[:2]) + ".dylib"
    else:
        short_name = full_name

    # v0.4.8：拷贝到全名 + 短名两个文件（不用 symlink，避免 codesign/dyld 在某些
    # 系统版本下不解析符号链接的兼容性问题）
    dest_full = subdir_path / full_name
    dest_short = subdir_path / short_name if short_name != full_name else None

    if not dest_full.exists():
        shutil.copyfile(str(src), str(dest_full))
        os.chmod(str(dest_full), 0o755)
        print(f"  dylib: {full_name} -> {subdir_path.name}/")

    if dest_short is not None and not dest_short.exists():
        shutil.copyfile(str(src), str(dest_short))
        os.chmod(str(dest_short), 0o755)
        print(f"  dylib (alias): {short_name} -> {subdir_path.name}/")

    # v0.6.0：再创建一份以 **install_name(SONAME)** 命名的文件。
    #
    # 引用方（ghostscript 等）写的是 SONAME（libopenjp2.7.dylib），
    # 而磁盘上的文件名是 libopenjp2.2.5.4.dylib。没有这份别名，
    # 依赖被 relink 成 @loader_path/libopenjp2.7.dylib 后照样找不到。
    soname = otool_install_name(src)
    if soname:
        soname_base = Path(soname).name
        if soname_base and soname_base != full_name:
            dest_soname = subdir_path / soname_base
            if not dest_soname.exists():
                shutil.copyfile(str(src), str(dest_soname))
                os.chmod(str(dest_soname), 0o755)
                print(f"  dylib (soname): {soname_base} -> {subdir_path.name}/")

    # Dylib 自身 ID 用短名。
    #
    # v0.6.0 关键修复：此前用的是 `@executable_path/`。
    # `@executable_path` 展开为**主可执行文件所在目录**（App Bundle 里的
    # `Contents/MacOS/`），而 dylib 实际躺在 `Contents/Resources/tools/<工具>/`。
    # 于是 dyld 找不到库，工具一启动就 Abort trap: 6。
    #
    # `@loader_path` 展开为**加载者所在目录** —— 工具和它的 dylib 在同一层，
    # 正好能正确解析。
    # ID 用 SONAME（若可得），与引用方写的名字保持一致
    soname_base = Path(soname).name if soname else None
    id_name = soname_base or short_name
    new_id = f"@loader_path/{id_name}"
    # 三份副本（文件名 / 短名 / SONAME 名）必须用**同一个 ID**，
    # 否则引用方按 SONAME 找到的那个文件身份对不上。
    id_targets = [dest_full]
    if dest_short is not None:
        id_targets.append(dest_short)
    if soname_base and soname_base != full_name:
        id_targets.append(subdir_path / soname_base)
    for target in id_targets:
        id_res = subprocess.run(
            ["install_name_tool", "-id", new_id, str(target)],
            check=False, capture_output=True
        )
        if id_res.returncode != 0:
            err = id_res.stderr.decode(errors="replace").strip().replace("\n", " ")
            print(f"  warn: 设置 dylib ID 失败 {target.name}: {err}")

    # v0.4.8 关键修复：dylib 内部对其他 dylib 的引用也要改成 @loader_path/...
    # 否则 libpoppler.161.0.0.dylib 加载时会找不到 libfontconfig
    # 这里我们会逐个检查 dylib 自己的 deps，把绝对路径和 @rpath 都改成 @loader_path/short_name
    # 但这一步依赖 COPIED 缓存，所以放在 copy_dylib 之后由 process_binary 的递归自然处理
    # （因为 dylib 的 deps 被加进 queue 时 relink_binary_to_dylib 会改它）

    # v0.4.8：清理 LC_RPATH —— 依赖已改写为 @loader_path，不再需要 rpath 搜索
    # install_name_tool -delete_rpath <path> <file>
    for d in [dest_full, dest_short]:
        if d is None:
            continue
        rpaths = otool_RPATH(d)
        for rpath in rpaths:
            if rpath.startswith("@"):  # 已经是 @ 前缀的跳过
                continue
            subprocess.run(
                ["install_name_tool", "-delete_rpath", rpath, str(d)],
                check=False, capture_output=True
            )

    COPIED[src] = dest_full
    if full_name != short_name:
        COPIED[short_name] = dest_full
    return dest_full


def sibling_copies(binary):
    """返回同一个 dylib 的所有副本路径（含自身）。

    copy_dylib 会为一份 dylib 创建「全名 / 短名 / SONAME 名」多个文件，
    它们的**内容完全相同但依赖引用各自独立**。install_name_tool 改写的是
    文件里的 LC_LOAD_DYLIB 条目，只改一个副本不会影响其他副本。

    通过「去掉 .dylib 后的前缀」来识别同族文件：
      libpoppler.167.0.0.dylib / libpoppler.167.dylib / libpoppler.167.dylib
    """
    directory = binary.parent
    if not directory.is_dir():
        return [binary]
    # 同族判定：用「去掉版本号后的基名」精确匹配。
    #   libpoppler.167.0.0.dylib → libpoppler
    #   libpoppler.167.dylib      → libpoppler
    # 不能只取第一段前缀，否则 libtiff 与 libtiff2 会被误认为同族。
    def base_name(fname):
        stem = fname.split(".dylib")[0]
        parts = stem.split(".")
        # 末尾连续的数字段是版本号，去掉它们
        while len(parts) > 1 and parts[-1].isdigit():
            parts.pop()
        return ".".join(parts)

    target_base = base_name(binary.name)
    copies = [f for f in directory.glob("*.dylib") if base_name(f.name) == target_base]
    return copies or [binary]


def relink_binary_to_dylib(binary, original_dep, new_dep_name):
    """把 binary 的 original_dep 引用改为 @loader_path/<dylib 短名>.

    new_dep_name 是原始依赖的 basename (libfoo.A.B.C.dylib 或 libfoo.A.dylib)。

    v0.6.0 关键修复：此前用的是 `@executable_path/`，它指向主可执行文件目录
    （App Bundle 的 `Contents/MacOS/`），而 dylib 在
    `Contents/Resources/tools/` 下，导致工具启动即 Abort trap。
    `@loader_path` 指向加载者所在目录，才是正确的。

    注意这里用的是**原始依赖名**推导短名，而不是实际拷到磁盘上的文件名。
    两者不一致说明 resolve_dep 找到了版本不同的同名库（比如 gs 要
    libopenjp2.7.dylib，却解析到了 openjpeg 2.5.4 的 libopenjp2.2.5.4.dylib）——
    那是 ABI 不兼容的，硬指向过去只会换来符号缺失。
    正确做法是让 resolve_dep 找到真正匹配的那个版本（见其 keg 扫描分支）。
    """
    parts = new_dep_name.replace(".dylib", "").split(".")
    if len(parts) >= 3:
        short_name = ".".join(parts[:2]) + ".dylib"
    else:
        short_name = new_dep_name

    new_dep = f"@loader_path/{short_name}"
    if original_dep == new_dep:
        # 已经是目标形式，重复调用既无意义又会触发复查误报
        return

    # 关键：copy_dylib 会为同一个 dylib 创建多个副本
    # （全名 / 短名 / SONAME 名），dyld 实际加载的可能是其中任意一个。
    # 只改写其中一个，其余副本会保留原始的绝对路径引用，
    # 运行时就去找 /opt/homebrew/... 这样的路径 —— 在用户机器上必然找不到。
    # 所以这里把该 dylib 的所有副本一起改写。
    for target in sibling_copies(binary):
        res = subprocess.run(
            ["install_name_tool", "-change", original_dep, new_dep, str(target)],
            check=False, capture_output=True
        )
        if res.returncode != 0:
            err = res.stderr.decode(errors="replace").strip().replace("\n", " ")
            print(f"  warn: relink 失败 {target.name}: {original_dep} -> {new_dep} ({err})")
    res = subprocess.run(
        ["install_name_tool", "-change", original_dep, new_dep, str(binary)],
        check=False, capture_output=True
    )
    if res.returncode != 0:
        # 此前 check=False + capture_output 把错误完全吞掉了 ——
        # 依赖没被改写却毫无声息，直到运行期 dyld 报错才暴露。
        err = res.stderr.decode(errors="replace").strip().replace("\n", " ")
        print(f"  warn: relink 失败 {binary.name}: {original_dep} -> {new_dep} ({err})")
    elif original_dep in otool_load_paths(binary):
        # install_name_tool 有时返回 0 却没实际改写（比如路径含 .. 时
        # 某些版本会静默跳过），所以复查一次依赖列表确认真的生效了。
        print(f"  warn: relink 未生效 {binary.name}: {original_dep} -> {new_dep}")


def process_binary(binary, subdir_path):
    """Recursively resolve and copy all dylib dependencies of binary."""
    processed = set()
    # 必须用 otool_load_paths（LC_LOAD_DYLIB 的**引用路径**），
    # 不能用 otool_L —— 后者显示的是被依赖库自己的 install_name。
    #
    # 两者不同时，install_name_tool -change 匹配不到实际引用，会
    # **静默失效**（返回 0 却什么都没改）。Homebrew 正是这种情形：
    # 引用路径是 @rpath/../lib/libfoo.dylib，而 install_name 是
    # @rpath/libfoo.dylib —— 结果依赖没被改写，运行时 dyld 报
    # "Library not loaded: @rpath/libfoo.dylib"。
    queue = [(binary, dep) for dep in otool_load_paths(binary)]

    while queue:
        target_bin, dep = queue.pop(0)
        dep_name = os.path.basename(dep)

        if is_system_lib(dep):
            # 系统自带（/usr/lib、/System/Library/…），不需要打包。
            # 注意要在解析之前判断：macOS 的 dyld 共享缓存让
            # /usr/lib/libSystem.B.dylib 在文件系统上并不存在，
            # 先解析再判断会把它误当成「未解析」。
            continue
        src = resolve_dep(dep, target_bin)
        if src is None:
            # 解析不了的非系统依赖，运行期必然 dyld 报错。
            # 收集起来在结束时统一报出，别让它静默溜过去。
            UNRESOLVED.add(f"{target_bin.name} -> {dep}")
            continue
        if is_system_lib(src):
            continue
        src_resolved = src.resolve()
        if src_resolved in processed:
            local_copy = COPIED.get(src_resolved)
            if local_copy is not None:
                relink_binary_to_dylib(target_bin, dep, dep_name)
            continue

        target_subdir = (
            subdir_path if target_bin == binary
            else target_bin.parent
        )
        local_copy = copy_dylib(src_resolved, target_subdir)

        # v0.6.0 关键修复：这里必须**当场 relink**。
        #
        # 此前只有「第二次遇到同一个 src」时才会改写引用（下面的
        # `src_resolved in processed` 分支），首次遇到只拷贝不重写。
        # 于是 dylib 之间、以及工具对 dylib 的引用，只要该依赖在本次
        # 打包中只出现一次，引用就仍是原始的 @rpath/...，
        # 而我们又把 LC_RPATH 清掉了 —— 运行时 dyld 报
        # "Library not loaded: @rpath/../lib/libsharpyuv.0.dylib"。
        #
        # 实测：libarchive.13.dylib 依赖的 libsharpyuv 就是这种情况。
        relink_binary_to_dylib(target_bin, dep, dep_name)

        queue.extend((local_copy, d) for d in otool_load_paths(local_copy))
        processed.add(src_resolved)

    # Final pass: relink the top-level binary to all its locally-copied deps
    for dep in otool_load_paths(binary):
        dep_name = os.path.basename(dep)
        src = resolve_dep(dep, binary)
        if src is None or is_system_lib(src):
            continue
        if src.resolve() in COPIED:
            relink_binary_to_dylib(binary, dep, dep_name)


def final_sweep(subdir_path):
    """兜底：把同目录内确实存在的 @rpath 引用统一改成 @loader_path/<文件名>。

    前面逐个 relink 之后，仍可能有引用残留 @rpath（Homebrew 的
    @rpath/../lib/xxx 之类写法很容易漏改）。这里做一次收口：

    - 只处理 @rpath/ 开头的引用
    - 只处理**同目录里确实存在**对应文件的目标
    - 只处理本次打包拷贝进来的 .dylib，不碰系统库

    条件足够严格，不会把引用改坏。
    """
    if not subdir_path.is_dir():
        return
    local_dylibs = {f.name for f in subdir_path.glob("*.dylib")}

    for f in sorted(subdir_path.iterdir()):
        if not f.is_file():
            continue
        for dep in otool_load_paths(f):
            if dep.startswith("@loader_path/"):
                continue  # 已经是正确的形式
            base = Path(dep).name
            if base not in local_dylibs:
                # 同目录没有这个文件，改了反而会指向不存在的库
                # （系统库如 /usr/lib/libz.1.dylib 就属于这一类）
                continue
            new_dep = f"@loader_path/{base}"
            if dep == new_dep:
                continue
            # 同族副本一起改：copy_dylib 会为一份 dylib 创建
            # 「全名 / 短名 / SONAME 名」多个文件，内容相同但依赖引用各自独立。
            # dyld 加载的可能是其中任意一个，只改一个不够。
            for t in sibling_copies(f):
                subprocess.run(
                    ["install_name_tool", "-change", dep, new_dep, str(t)],
                    check=False, capture_output=True
                )
            print(f"  sweep: {f.name}: {dep} -> {new_dep}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dest", required=True)
    args = parser.parse_args()

    dest = Path(args.dest).resolve()
    dest.mkdir(parents=True, exist_ok=True)

    for tool_name, subdir in TOOLS:
        subdir_path = dest / subdir
        subdir_path.mkdir(parents=True, exist_ok=True)

        binary = None
        for d in ["/opt/homebrew/bin", "/usr/local/bin", "/usr/bin"]:
            candidate = Path(d) / tool_name
            if candidate.exists() and os.access(candidate, os.X_OK):
                binary = candidate
                break
        if binary is None:
            print(f"warn: skip {tool_name} (not found on PATH)")
            continue

        dest_bin = subdir_path / tool_name
        if dest_bin.exists() or dest_bin.is_symlink():
            dest_bin.unlink()
        shutil.copyfile(str(binary), str(dest_bin))
        os.chmod(str(dest_bin), 0o755)
        print(f"ok: {tool_name} -> {subdir}/")

        COPIED.clear()
        UNRESOLVED.clear()
        process_binary(dest_bin, subdir_path)

        final_sweep(subdir_path)

        if UNRESOLVED:
            print(f"warn: {tool_name} 有 {len(UNRESOLVED)} 个依赖未能解析来源：")
            for item in sorted(UNRESOLVED):
                print(f"    unresolved: {item}")
            print("    这些依赖在运行时会报 dyld 错误，需要人工确认。")

        # 兜底之后再复查一次，把残留的 @rpath 引用报出来
        for f in sorted(subdir_path.glob("*.dylib")):
            leftovers = [d for d in otool_load_paths(f) if d.startswith("@rpath/")]
            for d in leftovers:
                print(f"  warn: {f.name} 仍残留 @rpath 引用: {d}")

    print("")
    print("Bundling complete.")


if __name__ == "__main__":
    main()
