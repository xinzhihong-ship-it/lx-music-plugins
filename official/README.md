# 官方插件

这里是播放器自带的 83 个插件，每个一个包。装好播放器就有，不用另外下载。

在播放器的「插件中心」里，点插件的「更多 → 卸载插件…」可以卸掉不要的；想要回来，在「插件市场」的「未安装」里点「安装」，或者把这里的包导入播放器。

主题、布局、语言和字体的包里是它们的全部内容。其他插件的代码编在播放器里，跟着播放器一起更新，包里只有说明；导入时播放器会把自带的那一个装回来。

## 播放引擎

| 插件 | 说明 |
| --- | --- |
| [MPV 专业播放引擎](audio.mpv-adapter.lxplugin) | 使用独立 MPV 进程播放本地或已缓冲音频，支持倍速、跳转与循环。 |
| [Rust 原生解码引擎（默认）](audio.rust-native.lxplugin) | Symphonia + Rodio 解码、设备枚举、5 种播放模式、倍速与实时进度。 |
| [浏览器播放](audio.web-stream.lxplugin) | 声音从打开的网页里出来，服务器和 NAS 不需要声卡。音效插件对它不起作用。 |

## 歌词引擎

| 插件 | 说明 |
| --- | --- |
| [歌曲调性](audio.song-key.lxplugin) | 歌曲缓冲完后识别调性和中途的转调，显示在歌词页歌名旁边，点击可以修改。每首歌只识别一次。可以把调性实时同步给 Auto-Tune。 |
| [桌面歌词](lyrics.desktop-overlay.lxplugin) | 透明置顶的歌词窗口：逐字点亮，单行、双行或翻译，横排或竖排，可锁定穿透并自定义字体、颜色与透明度。 |
| [歌词搜索与绑定](lyrics.finder.lxplugin) | 歌词不对时，在酷狗、QQ、网易云、酷我和咪咕搜索并预览，选定后固定给这首歌，也可以导入 LRC 文件。每首歌单独记住歌词偏移。 |
| [歌词岛](lyrics.island.lxplugin) | 屏幕顶部的黑色胶囊，显示正在唱的歌词。鼠标停留时展开成迷你播放器，可以拖到任意位置。 |
| [逐字 / 翻译 / 罗马音歌词引擎](lyrics.karaoke-engine.lxplugin) | 读取内嵌/缓存/在线歌词，解析逐字时间轴、双语翻译与 LRC 导出。 |
| [录音](lyrics.recorder.lxplugin) | 直播歌词和 K 歌里的录音按钮：录下麦克风的人声和电脑播放的音乐，可以存成无损的 FLAC、WAV 或 MP3 等格式，也可以分成两个文件。 |
| [K 歌](lyrics.sing.lxplugin) | 歌词页的 K 歌模式：逐字变色、开唱倒计时，下方滚动显示每个字的时间和音高，跟唱和直播时能提前看到下一句什么时候开始。音高由程序从歌曲里听出来，仅供参考。 |
| [音频频谱](lyrics.visualizer.lxplugin) | 歌词页封面下方随音乐起伏的频谱。只在显示时计算。声音由 MPV 或 Folia 播放时不显示。 |

## 音效与音频处理

| 插件 | 说明 |
| --- | --- |
| [十段均衡器](dsp.equalizer.lxplugin) | 31 Hz 到 16 kHz 十个频段，每段 ±15 dB，内置原版 9 套曲线，可另存自己的预设。也作用于 MPV 引擎。 |
| [升降调](dsp.pitch.lxplugin) | 不改变速度地升降音调，并让倍速播放保持原调。 |
| [环境混响](dsp.rooms.lxplugin) | 用真实空间的录音做卷积混响：教堂、大厅、电影院、电话等 13 种环境，可调原声与环境音量并另存。 |
| [3D 环绕](dsp.surround.lxplugin) | 声音绕着听者缓慢旋转，可调距离与转速，建议佩戴耳机。 |
| [VST3 效果器机架](dsp.vst3-bridge.lxplugin) | 在独立进程中加载 VST3 效果器，可排序、旁通、打开插件界面，并自动保存参数。用于 Rust 原生引擎。 |
| [音频格式转换](dsp.wav-converter.lxplugin) | 把本地或已下载的歌曲转换为 FLAC、ALAC、WAV、MP3（320 kbps）或 AAC，保留标签与封面；使用系统自带的编码器，找到 MPV 或 ffmpeg 时还支持 WavPack，在 macOS 上还支持 MP3。 |

## 字体

| 插件 | 说明 |
| --- | --- |
| [跟随主题](font.follow-theme.lxplugin) | 使用主题自己的字体。 |
| [系统字体](font.system.lxplugin) | 使用电脑上安装的任意一款字体，缺少的字由主题的字体补上。 |

## 系统集成

| 插件 | 说明 |
| --- | --- |
| [车机](integration.car.lxplugin) | 开车时用的大字界面，和车载屏幕上的歌单、歌名、歌词。安卓车机上自动打开。 |
| [设备同步](integration.device-sync.lxplugin) | 与其他电脑和 LX Music 手机版实时同步歌单与不喜欢的歌曲，兼容原版协议。默认不监听网络，局域网内为明文传输，合并前自动备份。 |
| [下载中心与断点续传](integration.downloader.lxplugin) | 多首同时下载，支持暂停、断点续传、自动重试与重启恢复；可选目录、命名方式、音质，写入标签、封面与歌词，并能在完成后自动转换格式。 |
| [Folia 对接](integration.folia-link.lxplugin) | 让本机的 Folia 搜歌、读取我的列表并控制播放，播放仍由本软件完成。只在本机开放，凭令牌访问。 |
| [Folia 歌词舞台](integration.folia-stage.lxplugin) | 把正在播放的歌曲、封面和逐字歌词推送到 Folia 的歌词舞台。 |
| [链接打开](integration.links.lxplugin) | 用 lxmusic:// 链接或启动参数 -search、-play 搜索、打开歌单和控制播放，格式与原版相同。 |
| [连接 LX 完整版](integration.lx-relay.lxplugin) | 本机运行着原版 LX Music 并开启「Folia 对接」时，可借用它播放在线歌曲、读取歌词。 |
| [MCP AI 协同服务（任何 AI 可控可改）](integration.mcp-server.lxplugin) | 标准 Model Context Protocol (HTTP POST /mcp & --mcp stdio)，让任意 AI 直接控制播放、调均衡器、改布局和编辑插件源码。 |
| [本机 OpenAPI](integration.open-api.lxplugin) | 随 Web 服务提供本机播放控制、歌词查询和实时状态订阅。 |
| [平台账号](integration.platform-accounts.lxplugin) | 扫码或 Cookie 登录 QQ 音乐、网易云、酷狗、哔哩哔哩和汽水音乐，读取自己的歌单与每日推荐，增删平台歌单里的歌（汽水音乐只能读取）。登录状态加密保存在本机。 |
| [插件市场](integration.plugin-market.lxplugin) | 浏览、安装和更新别人做的插件。安装前会写明插件访问哪些网站、要不要运行程序。只在打开市场时联网，连不上 GitHub 时自动换镜像，可以添加自己的线路和市场地址。 |
| [听歌识曲](integration.recognizer.lxplugin) | 录取 12 秒电脑声音或麦克风，比对 Shazam、酷狗和网易云，可选 ACRCloud。仅在点击识别后采集，录音不保存。 |
| [歌曲评论](integration.song-comments.lxplugin) | 在歌词页查看歌曲的热门评论和最新评论，支持网易云、QQ、酷狗、酷我、咪咕和汽水音乐。只在打开评论时联网。 |
| [系统托盘与快捷键](integration.tray-hotkeys.lxplugin) | 收到系统托盘后继续播放。窗口内快捷键、全局快捷键和键盘的播放键都可以在设置里修改。 |
| [软件更新](integration.updater.lxplugin) | 每天看两次有没有新版本，下载好以后在退出时换上。走和插件市场一样的线路，国内国外都能下。安装包要对得上发布时的签名和校验值才会装。 |
| [视频播放](integration.video-stage.lxplugin) | 在歌词页播放歌曲的视频，可以随时在画面和只听声音之间切换。支持哔哩哔哩歌曲（360p 到 8K）、本地视频文件和视频直链，可全屏。 |
| [歌单备份与 WebDAV 同步](integration.webdav-sync.lxplugin) | 导入导出 LXMC/JSON 歌单与全库备份；与 WebDAV 云端自动同步歌单，兼容原版文件，也可存取自定义音源。 |

## 界面语言

| 插件 | 说明 |
| --- | --- |
| [跟随系统](language.auto.lxplugin) | Windows 与浏览器使用的语言 |
| [English](language.en-us.lxplugin) | 英文界面。没有译文的内容保持中文。 |
| [简体中文](language.zh-cn.lxplugin) | 简体中文界面。 |
| [繁體中文](language.zh-tw.lxplugin) | 繁体中文界面，用词可以在自己的语言文件里改。 |

## 界面与布局

| 插件 | 说明 |
| --- | --- |
| [Apple Music 顶部播控布局（默认）](layout.apple-music.lxplugin) | 顶部一体化播控与中央 LCD 胶囊（点击封面进歌词舞台）+ 左侧可定义资料库 + 独立插件中心。 |
| [洛雪经典 · 底部播控布局](layout.classic-bottom.lxplugin) | 原版洛雪经典底部大封面播控栏（点封面切歌词舞台、模式/倍速/音质/桌面词常驻底栏）+ 顶部多平台栏。 |
| [紧凑专注布局](layout.zen-compact.lxplugin) | 更窄侧栏与高密度曲目行，适合小屏与 NAS 浏览器端。 |

## 曲库与列表

| 插件 | 说明 |
| --- | --- |
| [专辑封面](library.artwork.lxplugin) | 在播放栏和歌词页显示内嵌图片、同目录封面或平台专辑图。 |
| [歌曲屏蔽](library.dislike-list.lxplugin) | 按歌名、歌手或两者屏蔽歌曲，隐藏列表中的曲目并在连续播放时跳过。规则与原版互通，可随设备同步。 |
| [热门搜索](library.hot-search.lxplugin) | 在搜索页显示网易云、QQ、酷狗、酷我和咪咕的热门搜索词，每半小时更新一次。 |
| [原版 LX Music 歌单合并](library.legacy-lxdb-ro.lxplugin) | 第一次启动时把这台电脑上原版 LX Music 的歌单合并到这里，之后可在设置中再次导入。只读取原版的数据，不会改动。 |
| [本地音乐扫描与标签读取](library.local-folder.lxplugin) | Lofty 读取本地 FLAC/MP3/WAV/ALAC 标签、时长与内嵌封面。 |
| [原生 SQLite 曲库引擎](library.native-sqlite.lxplugin) | 在本机保存收藏、历史、待播清单和自建歌单。 |
| [搜索历史](library.search-history.lxplugin) | 在本机记录最近的搜索词，条数可在设置中调整，可清空或关闭。 |
| [搜索联想](library.search-tips.lxplugin) | 输入时按所选平台给出搜索建议。关闭后，输入的内容在搜索之前不会发送到任何平台。 |
| [WebDAV 远程音乐列表](library.webdav-remote.lxplugin) | 读取 HTTPS 目录中的歌曲，缓冲后播放。登录凭据仅保留在内存中。 |

## 音源

| 插件 | 说明 |
| --- | --- |
| [哔哩哔哩 (bili) · 搜索与播放](source.bilibili-public.lxplugin) | 搜索视频并直接播放其音频，合集按分 P 拆成单曲，支持视频链接与 BV 号、字幕歌词和相关推荐。登录后可用更高音质。 |
| [酷狗音乐 (kg) · 搜歌 / 11 榜单](source.kugou-public.lxplugin) | 酷狗实时搜歌（含 128k/320k/SQ Hash 解析）与 TOP500/飙升/网络红歌/抖音等 11 个官方榜单，自动对接落雪 kg 源播放。 |
| [酷我音乐 (kw) · 搜歌 / 11 榜单](source.kuwo-public.lxplugin) | 酷我实时搜歌与飙升/热歌/抖音/怀旧/华语/粤语等 11 个官方榜单，自动对接落雪 kw 源播放。 |
| [自定义音源](source.lx-sandbox.lxplugin) | 运行落雪音源脚本（.js，接口 2.0）。每个脚本用独立的内置引擎，接触不到文件和系统，用到时启动，闲置两分钟后释放内存。 |
| [咪咕音乐 (mg) · 搜歌与无损索引](source.migu-public.lxplugin) | 咪咕 v3 签名实时搜歌（含 copyrightId 与 PQ/HQ/SQ/ZQ24 音质标记），自动对接落雪 mg 源播放。 |
| [网易云音乐 (wy) · 搜歌 / 16 榜单 / 歌单广场](source.netease-public.lxplugin) | 网易云实时搜歌、16 个官方榜单、歌单广场分类浏览、外部歌单链接导入、相似歌曲与歌手热门。 |
| [企鹅 / QQ音乐 (tx) · 搜歌 / 11 榜单](source.qq-public.lxplugin) | 纯 Rust zzcSign 签名实时搜歌与 11 个官方排行榜（流行指数/热歌/新歌/飙升/说唱/抖音榜等），自动对接落雪 tx 源播放。 |
| [汽水音乐 (qs) · 搜索与播放](source.soda-public.lxplugin) | 搜索汽水音乐并播放免费歌曲，有歌单广场、四个榜单、逐字歌词和评论，可粘贴歌单、专辑和歌曲的分享链接。会员歌曲只公开试听片段，播放时会换到其他平台或自定义音源。 |
| [歌曲索引](source.song-index.lxplugin) | 搜索、播放和下载自己服务器或代码仓库里的歌曲。需要一个 JSON 列表，格式与原版的 GitCode 音乐索引相同，地址在设置的「连接与备份」里填写。 |

## 主题与外观

| 插件 | 说明 |
| --- | --- |
| [Apple 暗黑](theme.apple-dark.lxplugin) | macOS Apple Music 深空炭灰与玫瑰红点缀，通透毛玻璃侧栏与顶部 LCD 播控条。 |
| [Apple 明亮](theme.apple-light.lxplugin) | macOS Apple Music 纯白画布 + 浅灰磨砂侧栏 + 标志性玫瑰红强调色。 |
| [黑灯瞎火](theme.lx-black.lxplugin) | 原版配色，带背景图片。 |
| [蓝田生玉](theme.lx-blue.lxplugin) | 原版配色。 |
| [蛋雅深蓝](theme.lx-blue-plus.lxplugin) | 原版配色。 |
| [清热板蓝](theme.lx-blue2.lxplugin) | 原版配色。 |
| [近墨者黑](theme.lx-china-ink.lxplugin) | 原版配色，带背景图片。 |
| [Easy · 夜色](theme.lx-easy-dark.lxplugin) | 原版配色。 |
| [Easy · 晨光](theme.lx-easy-light.lxplugin) | 原版配色。 |
| [绿意盎然](theme.lx-green.lxplugin) | 原版配色。 |
| [灰常美丽](theme.lx-grey.lxplugin) | 原版配色。 |
| [新年快乐](theme.lx-happy-new-year.lxplugin) | 原版配色，带背景图片。 |
| [木叶之村](theme.lx-leaf.lxplugin) | 原版配色，带背景图片。 |
| [月里嫦娥](theme.lx-mid-autumn.lxplugin) | 原版配色，带背景图片。 |
| [青出于黑](theme.lx-ming.lxplugin) | 原版配色。 |
| [橙黄橘绿](theme.lx-orange.lxplugin) | 原版配色。 |
| [粉装玉琢](theme.lx-pink.lxplugin) | 原版配色。 |
| [重斤球紫](theme.lx-purple.lxplugin) | 原版配色。 |
| [热情似火](theme.lx-red.lxplugin) | 原版配色。 |

## 视频引擎

| 插件 | 说明 |
| --- | --- |
| [MPV 视频引擎](video.mpv.lxplugin) | 用 MPV 播放插件里的视频，能放的格式最多，画面就在播放器的窗口里。和音乐的 MPV 引擎用同一个程序，只装一次；还没有安装时先用系统解码。 |
| [系统解码](video.system.lxplugin) | 用系统或浏览器自带的解码器播放插件里的视频，优先用显卡或芯片。不用安装任何东西，能放的格式由系统决定。 |

## 视频播放器

| 插件 | 说明 |
| --- | --- |
| [标准视频播放器](video.player.lxplugin) | 视频下方的控制条：选集、进度、倍速、画质、音量和全屏。 |
