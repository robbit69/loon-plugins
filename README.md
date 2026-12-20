# loon-plugins

我的 Loon 插件。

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
