# loon-plugins

我的 Loon 插件与 Shadowrocket 模块。

## 国内应用直连

适合在中国大陆使用规则模式时，遇到微信发图转圈、抖音图文和评论加载慢，或国内应用绕到海外节点的情况。

| 客户端 | 订阅与安装 |
| --- | --- |
| Loon | [一键导入插件](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Frobbit69%2Floon-plugins%2Fmain%2FChinaDirect.lpx) · [ChinaDirect.lpx](https://raw.githubusercontent.com/robbit69/loon-plugins/main/ChinaDirect.lpx) |
| Shadowrocket（小火箭） | 复制 [ChinaDirect.module](https://raw.githubusercontent.com/robbit69/loon-plugins/main/ChinaDirect.module) 的链接，在「配置 → 模块 → ＋」中粘贴、下载并启用。将「全局路由」设为「配置」。 |

**小火箭模块地址**（直接复制）

```text
https://raw.githubusercontent.com/robbit69/loon-plugins/main/ChinaDirect.module
```

两版共用同一份规则和 DNS 映射。按客户端选一个即可，保留现有配置和节点，无需启用 HTTPS 解密。小火箭的[模块规则优先于主配置](https://github.com/LOWERTOP/Shadowrocket#模块)，如需对照，可在「配置 → 模块」里单独关闭。

插件让命中域名走 `DIRECT`，并为这些域名指定当前网络的系统 DNS。切换 Wi-Fi 和蜂窝网络时无需手改地址。覆盖微信、抖音、小红书、哔哩哔哩、淘宝、京东、美团、支付宝、高德、12306、飞书等服务。

- **使用范围**　只匹配清单中的域名。对于微信直接访问 IP 的 HTTP 请求，需同时匹配微信客户端标识和腾讯网络。插件不接管整个 `.cn` 或整个腾讯云网段。
- **排查冲突**　[本地规则优先于插件，插件优先于订阅规则](https://nsloon.app/docs/Rule/)。如有重复配置，可先停用本插件对照。已有连接可能需要重新建立。
- **网络选择**　请在信任当前网络 DNS 的情况下使用。指定域名的解析交给当前网络，其他域名保留原有 DNS 配置。在境外或遇到运营商解析异常时，可以停用插件。

### 自动更新

[GitHub Actions](https://github.com/robbit69/loon-plugins/actions/workflows/update-china-direct.yml) 每天北京时间 04:17 拉取两份上游数据，同时生成并核对两版文件。有实际变化才一起提交，构建或校验失败时保留上一版。也可以在工作流页面选择 **Run workflow** 手动检查。

客户端请订阅上面的远程地址。开启客户端的插件或模块自动更新后，新内容会在下次成功刷新时生效。只下载到本地的文件不会跟随仓库更新。需要立即生效时，可以手动刷新一次。

<details>
<summary>公开数据源与本地构建方法</summary>

[生成脚本](tools/build_china_direct.py) 从 [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community) 的应用分组中选取域名，使用 [felixonmars/dnsmasq-china-list](https://github.com/felixonmars/dnsmasq-china-list) 的国内加速清单交叉筛选。后者省略 `.cn`，这部分只选指定分组内的具体服务。上游的 DNS 服务器地址不会写入插件。

脚本跳过跨分组引用、带属性条目和正则规则，合并重复后缀。对同时承载境内外业务的少数主域名，只保留主域名本身和选定的业务分支。构建时检查关键应用和海外例外。生成文件内附两份上游的版本与许可。

在本仓库根目录使用 Python 3.9 或更新版本运行以下命令。更新时请使用干净的上游检出，复现某个版本时先检出插件头部记录的两份提交。

```sh
git clone --depth 1 https://github.com/v2fly/domain-list-community.git ../domain-list-community
git clone --depth 1 https://github.com/felixonmars/dnsmasq-china-list.git ../dnsmasq-china-list
python3 tools/build_china_direct.py ../domain-list-community ../dnsmasq-china-list
git diff -- ChinaDirect.lpx ChinaDirect.module
```

发布前请分别检查两端的关键线路。发布后，在 Loon 更新插件，或在小火箭中选择「配置 → 模块 → 更新模块」。

</details>

## iCloud 直连（iCloud-Direct.lpx）

开着代理时 iCloud 照片打不开时用：让 iCloud / Apple 服务走直连，并指定用 223.5.5.5 解析。

在 Loon 里添加插件，粘贴这个地址：
https://raw.githubusercontent.com/robbit69/loon-plugins/main/iCloud-Direct.lpx

## Tailscale 回家（iPhone / iPad）

[一键导入 Loon](https://www.nsloon.com/openloon/import?plugin=https%3A%2F%2Fraw.githubusercontent.com%2Frobbit69%2Floon-plugins%2Fmain%2FTailscale-Home.lpx) · [订阅原文](https://raw.githubusercontent.com/robbit69/loon-plugins/main/Tailscale-Home.lpx)

1. 在手机的 Loon 中连接自己的 Tailscale 节点，使用规则模式，保持 MagicDNS 和接收子网路由开启。家里的子网路由器需要在线并已获准发布相应网段。
2. 导入并启用插件，首次选择指向该节点的策略组。如果没有现成的组，可以新建一个手动选择组，只加入该 Tailscale 节点。
3. 以后直接更新这个插件即可。若在家希望直连，可用 SSID 策略组，把自家 Wi-Fi 指向 DIRECT，把蜂窝网络和其他 Wi-Fi 指向 Tailscale 节点。

### 作用范围

- **已加入 Tailscale 的设备**由 Loon 的 MagicDNS 规则按设备信息自动分流。插件无需维护设备列表，也不会把整个运营商共享地址段转进隧道。目标设备仍须允许相应入站连接。
- **家庭网络**匹配 `192.168.31.0/24` 内的 IPv4 地址，以及能解析到该网段且未被更高优先级规则接管的域名。新设备获得该网段地址后无需更新插件。插件不提供 DNS 记录，也不转发 Bonjour 组播。
- **优先级**需要 Loon Build 1007 或以上版本。插件中的 `include-tun` 可覆盖更宽的 `bypass-tun`。本地直连规则优先于插件，若冲突请单独处理。插件规则优先于订阅规则。
- **同网段冲突**外地 Wi-Fi 如果也使用这个网段，启用后同地址的请求可能被发回家。可临时停用插件，或切到蜂窝网络验证。

[节点和子网路由](https://nsloon.app/docs/Node/) · [插件策略](https://nsloon.app/docs/Plugin/) · [路由优先级](https://nsloon.app/docs/General/)
