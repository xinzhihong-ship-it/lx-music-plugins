#!/usr/bin/env python3
"""检查插件包，并生成市场的 index.json。只用 Python 自带的库。

  python tools/market.py check            检查 packages/ 里的全部插件包
  python tools/market.py check a.lxplugin 只检查这几个
  python tools/market.py build            检查，然后写 index.json（每个插件只列最新的版本）
  python tools/market.py pack 清单.plugin.json [别的文件…]   把插件文件夹里的插件打包进 packages/
  python tools/market.py official http://127.0.0.1:端口   从正在运行的播放器生成 official/，请用全新的数据目录启动
"""
import datetime, hashlib, io, json, pathlib, re, subprocess, sys, time, urllib.parse, urllib.request, zipfile, zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PACKAGES = ROOT / "packages"
OFFICIAL = ROOT / "official"
# 这些种类的设置就是插件的内容，别的种类里是这台电脑上的设置，不放进包里。
LOOKS = {"theme": "主题", "layout": "布局", "language": "语言", "font": "字体"}
# 播放器能读的最大的包。
LARGEST, UNPACKED, FILES = 64 << 20, 160 << 20, 4000
# 看着像密钥的内容。只提醒，不拦：是不是要公开由作者决定。
SECRETS = re.compile(r"ghp_[A-Za-z0-9]{30,}|github_pat_\w{30,}|sk-[A-Za-z0-9_-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|AKIA[0-9A-Z]{16}")


class Bad(Exception):
    pass


def need(ok, why):
    if not ok:
        raise Bad(why)


def version(text):
    main, _, early = text.strip().lstrip("vV").partition("-")
    numbers = [int(re.match(r"\d*", n).group() or 0) for n in main.split(".")]
    while numbers and numbers[-1] == 0:
        numbers.pop()
    return numbers, not early, early


def look(name, raw):
    """What the index says about the plugins of this package, and what the maintainer should look at.
    Raises `Bad` only if the player could not install it: what a plugin is for is nobody's business here."""
    notes = []
    need(len(raw) <= LARGEST, f"超过 {LARGEST >> 20} MB")
    try:
        archive = zipfile.ZipFile(io.BytesIO(raw))
    except zipfile.BadZipFile:
        raise Bad("不是有效的插件包（zip）")
    entries = [e for e in archive.infolist() if not e.is_dir()]
    need(len(entries) <= FILES and sum(e.file_size for e in entries) <= UNPACKED, "文件太多或太大")
    files = {}
    for e in entries:
        path = e.filename
        parts = path.split("/")
        need(not re.search(r"[\\:\0]", path) and all(p not in ("", ".", "..") for p in parts), f"路径无效：{path}")
        # Windows 会去掉结尾的点和空格，~1 是长文件名的另一个名字，这样的文件会变成别的文件。
        need(not any(p.endswith((".", " ")) or re.search(r"~\d|[\x01-\x1f]", p) for p in parts), f"文件名在 Windows 上不能用：{path}")
        if any(p.startswith(".") for p in parts) or path.startswith("__MACOSX/"):
            continue
        need(path.lower() not in {p.lower() for p in files}, f"有两个 {path}")
        need(e.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED) and not e.flag_bits & 1, f"不支持的压缩方式：{path}")
        files[path] = archive.read(e)
    manifests = [p for p in files if p.endswith(".plugin.json")]
    need(manifests, "包里没有插件，缺少 .plugin.json")
    for path, data in files.items():
        if path.rsplit(".", 1)[-1] in ("js", "json", "txt", "md") and SECRETS.search(data.decode("utf-8", "ignore")):
            notes.append(f"{path} 里像是有密钥，上架后所有人都能看到")
    return [one(name, raw, files, path, notes) for path in manifests], notes


def one(name, raw, files, path, notes):
    try:
        m = json.loads(files[path].decode("utf-8-sig"))
    except ValueError as e:
        raise Bad(f"{path} 不是有效的 JSON：{e}")
    need("/" in path and not path.startswith("overrides/"), "清单要放在 scripts/、themes/、sources/ 之类的文件夹里")
    for key in ("id", "name", "version", "group", "runtime", "permissions", "config"):
        need(key in m, f"清单缺少 {key}")
    need(re.fullmatch(r"(?=.*\.)[A-Za-z0-9._-]{3,100}", m["id"]), "id 只用字母、数字、点和连字符，中间要有点，例如 user.integration.my-plugin")
    need(re.search(r"\d", m["version"]) and len(m["version"]) <= 40, "版本号里要有数字，例如 1.0.0，播放器靠它知道有没有更新")
    need(m["name"].strip(), "请写上名称")
    # 播放器只会运行这两种。要用别的程序，就由脚本来启动。
    need(m["runtime"] in ("declarative-file", "sandboxed-script"), "runtime 要写 sandboxed-script（脚本）或 declarative-file（只有配置）。要启动程序，在脚本插件的 permissions 里写 programs")
    source = m["group"] == "source"
    hosts, programs = [], []
    for p in m["permissions"]:
        kind, scope = p.get("kind"), p.get("scope") or []
        need(kind == "pure" or m["runtime"] == "sandboxed-script" and kind in ("net-domains", "commands", "programs"), f"播放器没有给插件用的 {kind} 权限")
        if kind == "net-domains":
            need(all(h.strip() and ".." not in h for h in scope), "网站地址写得不对")
            hosts += scope
        if kind == "programs":
            programs += scope
    for key in ("script_file", "font_file", "picture"):
        rel = m["config"].get(key)
        need(not rel or rel in files or key == "picture" and "/" not in rel, f"包里没有 {rel}")
    if m["runtime"] == "sandboxed-script":
        need(m["config"].get("script_file"), "脚本插件缺少 script_file")
    # 音源不受清单限制，哪里都能访问，所以照实写。
    if source:
        hosts = ["*"]
    if programs:
        notes.append(f"「{m['name']}」要运行程序：{'、'.join(programs)}")
    about = m.get("market") if isinstance(m.get("market"), dict) else {}
    home = str(about.get("homepage") or (source and m["config"].get("homepage")) or "")
    author = str(m.get("author") or "").strip()
    return {
        "id": m["id"], "name": m["name"].strip()[:60], "version": m["version"], "author": "" if author == "User" else author[:60], "description": str(m.get("description") or "").strip()[:500], "group": m["group"],
        "file": f"packages/{name}", "sha256": hashlib.sha256(raw).hexdigest(), "size": len(raw), "updated": "", "news": str(about.get("news", ""))[:300], "homepage": home if home.startswith("https://") else "",
        "license": str(about.get("license", ""))[:40], "hosts": hosts, "programs": programs, "player": str(about.get("player", "")),
    }


def day(path):
    """When the file came into the repository, today if it is new."""
    try:
        said = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(path)], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except OSError:
        said = ""
    return said or datetime.date.today().isoformat()


def check(paths):
    good, bad = [], 0
    for path in paths:
        try:
            need(re.fullmatch(r"[^\\/:*?\"<>|\x00-\x1f]+\.lxplugin", path.name) and not path.name.startswith("."), "文件名要以 .lxplugin 结尾")
            items, notes = look(path.name, path.read_bytes())
            for item in items:
                item["updated"] = day(path)
                same = [o for o in good + items if o is not item and o["id"] == item["id"] and o["version"] == item["version"]]
                need(not same, f"和 {same and same[0]['file']} 是同一个版本，请先改版本号")
                # Nobody should get an update from somebody else without the maintainer knowing.
                notes += [f"「{item['name']}」原来的作者是 {o['author'] or '（没有写）'}，这次是 {item['author'] or '（没有写）'}" for o in good if o["id"] == item["id"] and o["author"] != item["author"]][:1]
            good += items
            for item in items:
                print(f"通过  {path.name}  {item['name']} {item['version']}  访问：{'、'.join('任何网站' if h == '*' else h for h in item['hosts']) or '不联网'}{'  要运行程序：' + '、'.join(item['programs']) if item['programs'] else ''}")
            for note in dict.fromkeys(notes):
                print(f"  请留意：{note}")
        except (Bad, UnicodeDecodeError, zipfile.BadZipFile, zlib.error, RuntimeError, AttributeError, TypeError, KeyError) as e:
            bad += 1
            print(f"没有通过  {path.name}：{e}")
    return good, bad


def pack(args):
    manifest = pathlib.Path(args[0]).resolve()
    folder = manifest.parent.parent
    m = json.loads(manifest.read_text("utf-8-sig"))
    paths = [manifest] + [folder / m["config"][k] for k in ("script_file", "font_file", "picture") if "/" in (m["config"].get(k) or "")] + [pathlib.Path(a).resolve() for a in args[1:]]
    PACKAGES.mkdir(exist_ok=True)
    to = PACKAGES / f"{m['id'].rsplit('.', 1)[-1]}-{m['version']}.lxplugin"
    with zipfile.ZipFile(to, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path in dict.fromkeys(paths):
            # A fixed day: the same files give the same package.
            info = zipfile.ZipInfo(path.relative_to(folder).as_posix(), (1980, 1, 1, 0, 0, 0))
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(info, path.read_bytes())
    print(to)
    return check([to])[1]


def official(player):
    """One package for every plugin that comes with the player, and a page that lists them."""
    ask = lambda path: urllib.request.urlopen(player.rstrip("/") + path, timeout=20)
    snap = json.load(ask("/api/snapshot"))
    labels = {g["id"]: g["label"] for g in snap["sidebar_groups"]}
    OFFICIAL.mkdir(exist_ok=True)
    for old in OFFICIAL.glob("*.lxplugin"):
        old.unlink()
    parts = {}
    for rec in snap["plugins"]:
        m = rec["manifest"]
        if not rec["built_in"]:
            continue
        group = m["group"]
        m = {k: v for k, v in m.items() if k not in ("source_path", "editable")}
        files, folder = {}, group if group in ("lyrics", "library") else group + "s"
        if group not in LOOKS:
            m["config"] = {}
        picture = str(m["config"].get("picture") or "")
        if picture.startswith("builtin:"):
            data = ask("/api/theme-picture?id=" + urllib.parse.quote(m["id"])).read()
            ending = "png" if data[:4] == b"\x89PNG" else "jpg"
            m["config"]["picture"] = f"{folder}/{picture.split(':', 1)[1]}.{ending}"
            files[m["config"]["picture"]] = data
        files[f"{folder}/{m['id']}.plugin.json"] = (json.dumps(m, ensure_ascii=False, indent=2) + "\n").encode()
        with zipfile.ZipFile(OFFICIAL / f"{m['id']}.lxplugin", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for path, data in sorted(files.items()):
                info = zipfile.ZipInfo(path, (1980, 1, 1, 0, 0, 0))
                info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
                z.writestr(info, data)
        cell = lambda text: str(text).replace("|", "\\|").replace("\n", " ")
        parts.setdefault(labels.get(group, group), []).append(f"| [{cell(m['name'])}]({m['id']}.lxplugin) | {cell(m['description'])} |")
    count = sum(map(len, parts.values()))
    page = f"""# 官方插件

这里是播放器自带的 {count} 个插件，每个一个包。装好播放器就有，不用另外下载。

在播放器的「插件中心」里，点插件的「更多 → 卸载插件…」可以卸掉不要的；想要回来，在「插件市场」的「未安装」里点「安装」，或者把这里的包导入播放器。

主题、布局、语言和字体的包里是它们的全部内容。其他插件的代码编在播放器里，跟着播放器一起更新，包里只有说明；导入时播放器会把自带的那一个装回来。
"""
    for label, rows in parts.items():
        page += f"\n## {label}\n\n| 插件 | 说明 |\n| --- | --- |\n" + "\n".join(rows) + "\n"
    (OFFICIAL / "README.md").write_text(page, "utf-8", newline="\n")
    print(f"official/：{count} 个插件")
    return 0


def add_downloads(latest, stats):
    """Only the market operator can supply counters, never the package manifest."""
    if not isinstance(stats, dict):
        raise Bad("download_stats 应按插件 id 填写")
    for plugin, counts in stats.items():
        if not isinstance(counts, dict):
            raise Bad(f"{plugin} 的下载统计格式不正确")
        for key in ("downloads", "downloads_7d"):
            if key not in counts:
                continue
            value = counts[key]
            if type(value) is not int or not 0 <= value <= 2**53 - 1:
                raise Bad(f"{plugin} 的 {key} 必须是非负安全整数")
            if plugin in latest:
                latest[plugin][key] = value
        if "downloads" in counts and counts.get("downloads_7d", 0) > counts["downloads"]:
            raise Bad(f"{plugin} 的近七天下载量超过累计下载量")


def main():
    what, args = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if what == "pack" and args:
        return pack(args)
    if what == "official" and args:
        return official(args[0])
    if what not in ("check", "build"):
        print(__doc__)
        return 2
    good, bad = check([pathlib.Path(a) for a in args] or sorted(p for p in PACKAGES.glob("*") if p.name not in (".gitkeep", "README.md")))
    if what == "build" and not bad:
        market = json.loads((ROOT / "market.json").read_text("utf-8"))
        latest = {}
        for item in good:
            if item["id"] not in latest or version(item["version"]) > version(latest[item["id"]]["version"]):
                latest[item["id"]] = item
        try:
            add_downloads(latest, market.pop("download_stats", {}))
        except Bad as e:
            print(e, file=sys.stderr)
            return 1
        plugins = sorted(latest.values(), key=lambda i: (i["updated"], i["id"]), reverse=True)
        # 播放器同时问几条线路，用 made 认出最新的一份。内容没变就不改它。
        try:
            before = json.loads((ROOT / "index.json").read_text("utf-8"))
        except (OSError, ValueError):
            before = {}
        made = before.pop("made", 0)
        if not made or before != {"format": 1, **market, "plugins": plugins}:
            made = max(int(time.time()), made + 1)
        index = {"format": 1, **market, "made": made, "plugins": plugins}
        (ROOT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n")
        print(f"index.json：{len(latest)} 个插件")
    return 1 if bad else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    sys.exit(main())
