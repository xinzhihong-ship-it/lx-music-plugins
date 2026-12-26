#!/usr/bin/env python3
"""检查插件包，并生成市场的 index.json。只用 Python 自带的库。

  python tools/market.py check            检查 packages/ 里的全部插件包
  python tools/market.py check a.lxplugin 只检查这几个
  python tools/market.py build            检查，然后写 index.json（每个插件只列最新的版本）
  python tools/market.py pack 清单.plugin.json [别的文件…]   把插件文件夹里的插件打包进 packages/
"""
import datetime, hashlib, io, json, pathlib, re, subprocess, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PACKAGES = ROOT / "packages"
LARGEST, UNPACKED, FILES = 64 << 20, 160 << 20, 400
ENDINGS = set("js json css txt md lrc csv tsv wasm glsl png jpg jpeg webp gif svg ico ttf otf ttc woff woff2 mp3 ogg opus wav flac m4a mp4 webm".split())
GROUPS = {"theme", "layout", "language", "font", "audio-engine", "audio-dsp", "lyrics", "library", "integration"}
RUNTIMES = {"declarative-file", "sandboxed-script"}
KINDS = {"declarative-file": {"pure"}, "sandboxed-script": {"pure", "net-domains", "commands", "programs"}}
# 这些不会原样出现在正常的脚本里。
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
    """What the index says about this package. Raises `Bad` with the reason if it cannot be listed."""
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
        need(not any(p.startswith(".") for p in parts), f"不要放隐藏文件：{path}")
        need(path.lower() not in {p.lower() for p in files}, f"有两个 {path}")
        need(e.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED) and not e.flag_bits & 1, f"不支持的压缩方式：{path}")
        files[path] = archive.read(e)
    manifests = [p for p in files if p.endswith(".plugin.json")]
    need(len(manifests) == 1, "一个包里要正好有一个 .plugin.json")
    for path in files:
        need("/" not in path or path.rsplit(".", 1)[-1].lower() in ENDINGS, f"不能放这种文件：{path}")
    try:
        m = json.loads(files[manifests[0]].decode("utf-8-sig"))
    except ValueError as e:
        raise Bad(f"{manifests[0]} 不是有效的 JSON：{e}")
    need("/" in manifests[0] and not manifests[0].startswith("overrides/"), "清单要放在 scripts/、themes/ 之类的文件夹里")
    for key in ("id", "name", "version", "author", "description", "group", "runtime", "permissions", "config"):
        need(key in m, f"清单缺少 {key}")
    need(re.fullmatch(r"user\.[A-Za-z0-9._-]{3,90}", m["id"]), "id 要以 user. 开头，只用字母、数字、点和连字符")
    need(re.fullmatch(r"\d+(\.\d+){1,3}(-[\w.]+)?", m["version"]), "版本号要像 1.0.0")
    need(1 <= len(m["name"].strip()) <= 24 and 4 <= len(m["description"].strip()) <= 200, "名称最多 24 个字，说明 4 到 200 个字")
    need(m["author"].strip() and len(m["author"]) <= 40 and m["author"] != "User", "请在 author 写上作者")
    need(m["group"] in GROUPS, "市场不收音源脚本和未知分类" if m["group"] == "source" else f"没有「{m['group']}」这个分类")
    need(m["runtime"] in RUNTIMES, "只收脚本和配置，不收外部程序")
    allowed, hosts, programs = KINDS[m["runtime"]], [], []
    for p in m["permissions"]:
        need(p.get("kind") in allowed, f"不能申请 {p.get('kind')} 权限")
        scope = p.get("scope") or []
        if p["kind"] == "net-domains":
            for host in scope:
                need(re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,}", host), f"网站要写完整的域名，不能用通配符：{host}")
            hosts += scope
        if p["kind"] == "programs":
            programs += scope
    for key in ("script_file", "font_file", "picture"):
        rel = m["config"].get(key)
        need(not rel or rel in files or key == "picture" and "/" not in rel, f"包里没有 {rel}")
    if m["runtime"] == "sandboxed-script":
        need(m["config"].get("script_file"), "脚本插件缺少 script_file")
    for path, data in files.items():
        if path.rsplit(".", 1)[-1] in ("js", "json", "txt", "md"):
            need(not SECRETS.search(data.decode("utf-8", "ignore")), f"{path} 里像是有密钥，请删掉再提交")
    about = m.get("market") or {}
    need(isinstance(about, dict), "market 要写成 { }")
    home = about.get("homepage", "")
    need(not home or home.startswith("https://"), "主页要以 https:// 开头")
    return {
        "id": m["id"], "name": m["name"].strip(), "version": m["version"], "author": m["author"].strip(), "description": m["description"].strip(), "group": m["group"],
        "file": f"packages/{name}", "sha256": hashlib.sha256(raw).hexdigest(), "size": len(raw), "updated": "", "news": str(about.get("news", ""))[:300], "homepage": home,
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
            need(re.fullmatch(r"[A-Za-z0-9._-]+\.lxplugin", path.name), "文件名只用字母、数字和连字符，以 .lxplugin 结尾")
            item = look(path.name, path.read_bytes())
            item["updated"] = day(path)
            same = [o for o in good if o["id"] == item["id"] and o["version"] == item["version"]]
            need(not same, f"和 {same and same[0]['file']} 是同一个版本，请先改版本号")
            good.append(item)
            print(f"通过  {path.name}  {item['name']} {item['version']}  访问：{'、'.join(item['hosts']) or '不联网'}{'  要运行程序：' + '、'.join(item['programs']) if item['programs'] else ''}")
        except (Bad, UnicodeDecodeError, zipfile.BadZipFile, AttributeError, TypeError) as e:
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


def main():
    what, args = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if what == "pack" and args:
        return pack(args)
    if what not in ("check", "build"):
        print(__doc__)
        return 2
    good, bad = check([pathlib.Path(a) for a in args] or sorted(p for p in PACKAGES.glob("*") if p.name != ".gitkeep"))
    if what == "build" and not bad:
        market = json.loads((ROOT / "market.json").read_text("utf-8"))
        latest = {}
        for item in good:
            if item["id"] not in latest or version(item["version"]) > version(latest[item["id"]]["version"]):
                latest[item["id"]] = item
        index = {"format": 1, **market, "plugins": sorted(latest.values(), key=lambda i: (i["updated"], i["id"]), reverse=True)}
        (ROOT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n")
        print(f"index.json：{len(latest)} 个插件")
    return 1 if bad else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    sys.exit(main())
