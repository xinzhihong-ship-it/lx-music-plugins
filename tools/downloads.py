"""After `market.py build` on main: how often every plugin was taken, all of its versions together.

GitHub counts only the files of a release. So the package of every plugin lies in the release `market-packages`, and the
list points there. A version that a newer one replaced is deleted a day later, here and in packages/: lists that are some
hours old still ask for it. What was counted for it stays in download-history.json.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from market import add_downloads

ROOT = Path(__file__).resolve().parents[1]
TAG = "market-packages"
KEPT = 1  # days a replaced version can still be had
ABOUT = {"tag_name": TAG, "name": "插件包", "make_latest": "false",
         "body": "插件市场的安装包，由程序自动放在这里，用来统计下载次数。请在播放器的「插件中心 → 插件市场」里安装。"}


def request(url, data=None, method=None):
    headers = {"Accept": "application/vnd.github+json", "Authorization": "Bearer " + os.environ["GH_TOKEN"]}
    if isinstance(data, dict):
        data = json.dumps(data).encode()
    elif data is not None:
        headers["Content-Type"] = "application/octet-stream"
    with urlopen(Request(url, headers=headers, data=data, method=method), timeout=60) as response:
        return json.loads(response.read() or "null")


def release_of(base, api):
    try:
        release = api(f"{base}/tags/{TAG}")
    except HTTPError as e:
        if e.code != 404:
            raise
        release = api(base, ABOUT)
    if release["draft"] or release["tag_name"] != TAG:
        raise ValueError("market-packages 应该是公开的 Release")
    return int(release["id"])


def sync(items, history, day, repo, api=request, root=ROOT):
    """Only validated index entries can select a package. Never run its contents."""
    if not items:
        return
    if any("downloads" in i or "downloads_7d" in i for i in items):
        raise ValueError("已有手动下载统计，请只选择一种统计来源")
    base = f"https://api.github.com/repos/{repo}/releases"
    release_id = release_of(base, api)
    assets, page = {}, 1
    while True:
        batch = api(f"{base}/{release_id}/assets?per_page=100&page={page}")
        assets.update((a["name"], a) for a in batch)
        if len(batch) < 100:
            break
        page += 1

    folder = (root / "packages").resolve()
    now, named = set(), set()
    for item in items:
        name = item["sha256"] + ".lxplugin"
        path = (root / item["file"]).resolve()
        if path.parent != folder or path.suffix != ".lxplugin":
            raise ValueError("插件文件位置无效")
        now.add(path.name)
        named.add(name)
        if name not in assets or assets[name]["state"] != "uploaded":
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() != item["sha256"]:
                raise ValueError("插件包在检查后发生了变化")
            if name in assets:  # An upload that broke off.
                api(f"{base}/assets/{assets[name]['id']}", None, "DELETE")
            assets[name] = api(f"https://uploads.github.com/repos/{repo}/releases/{release_id}/assets?name={name}", data)

    for item in items:
        name = item["sha256"] + ".lxplugin"
        row = history.setdefault(item["id"], {"files": {}, "days": {}})
        row["files"].setdefault(name, 0)
        for file, previous in row["files"].items():
            asset = assets.get(file)
            if not asset and file != name:
                continue  # Deleted after a newer version came. What was counted stays.
            if asset["state"] != "uploaded" or asset.get("digest") not in (None, "sha256:" + file.removesuffix(".lxplugin")):
                raise ValueError(f"发布文件未通过校验 {file}")
            count = asset["download_count"]
            if type(count) is not int or count < previous:
                raise ValueError(f"下载量异常 {file}")
            row["files"][file] = count
        item["file"] = f"https://github.com/{repo}/releases/download/{TAG}/{name}"
        total = sum(row["files"].values())
        days = row["days"]
        # Only report a week with a known baseline. Newly uploaded files start at zero.
        if not days and not total:
            row["since"] = day
        stats = {"downloads": total}
        if str(day - 7) in days:
            stats["downloads_7d"] = total - days[str(day - 7)]
        elif row.get("since", 0) > day - 7:
            stats["downloads_7d"] = total
        days[str(day)] = total
        row["days"] = {k: v for k, v in days.items() if day - 7 <= int(k) <= day}
        add_downloads({item["id"]: item}, {item["id"]: stats})

    # What nothing in the list needs any more, and since when. Its count was read above.
    since = history.setdefault("", {}).setdefault("replaced", {})
    old = {"packages/" + p.name for p in folder.glob("*.lxplugin")} - {"packages/" + n for n in now}
    counted = {f for key, row in history.items() if key for f in row["files"]}
    old |= {n for n in assets if n in counted and n not in named}
    for gone in set(since) - old:
        del since[gone]
    for file in sorted(old):
        if day - since.setdefault(file, day) < KEPT:
            continue
        if file.startswith("packages/"):
            (root / file).unlink()
        else:
            api(f"{base}/assets/{assets[file]['id']}", None, "DELETE")
        del since[file]
        print(f"删除旧版本 {file}")


def settled(catalog, before):
    """The time in the list only moves when something in it did, so that nothing is handed in every day."""
    same = lambda c: {k: v for k, v in c.items() if k != "made"}
    last = before.get("made", 0)
    if last and same(catalog) == same(before):
        catalog["made"] = last
    elif catalog.get("made", 0) <= last:  # market.py saw no change, but the counts did.
        catalog["made"] = max(int(time.time()), last + 1)
    return catalog


if __name__ == "__main__":
    index = ROOT / "index.json"
    counters = ROOT / "download-history.json"
    catalog = json.loads(index.read_text("utf-8"))
    history = json.loads(counters.read_text("utf-8")) if counters.exists() else {}
    sync(catalog["plugins"], history, int(time.time() // 86400), os.environ["GITHUB_REPOSITORY"])
    try:
        before = json.loads(subprocess.run(["git", "show", "HEAD:index.json"], cwd=ROOT, capture_output=True, check=True).stdout)
    except (subprocess.CalledProcessError, ValueError):
        before = {}
    for path, data in ((index, settled(catalog, before)), (counters, history)):
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n")
