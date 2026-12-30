#!/usr/bin/env python3
"""从两份公开规则生成 Loon 插件和 Shadowrocket 模块，运行方法见 README。"""
import re
import subprocess
import sys
from pathlib import Path

# 显式选择上游分组，只用各文件直接列出的域名。跨产品 include 容易引入海外业务。
GROUPS = {
    "微信、QQ 与腾讯服务": "tencent tencent-dev",
    "抖音、头条、快手与小红书": "douyin bytedance kuaishou xiaohongshu",
    "微博、知乎与社区": "sina zhihu douban jianshu hupu coolapk nga okjike",
    "视频与直播": "bilibili bilibili-cdn iqiyi youku hunantv cctv douyu huya",
    "音乐、播客与阅读": "tencent-tme netease kugou kuwo ximalaya xiaoyuzhou lizhi yuewen dedao fqnovel",
    "购物与支付": "alibaba aliyun jd pinduoduo suning smzdm dewu dangdang unionpay",
    "银行与行情": "category-bank-cn icbc ccb boc cmb citic pingan eastmoney xueqiu",
    "本地生活与快递": "meituan eleme cainiao sf-express kuaidi100 sto-express yto-express zto-express yundaex chinapost",
    "地图、打车与旅行": "amap didi airchina ctrip tongcheng mafengwo",
    "搜索、工具与网盘": "baidu sogou qihoo360 uc aliyun-drive 115 category-netdisk-cn lanzou kingsoft",
    "办公、学习与招聘": "dingtalk feishu wps category-collaborate-cn chaoxing cnki xueersi yuanfudao zuoyebang shanbay 51job 58tongcheng lianjia qcc tianyancha",
    "开发者社区": "csdn gitee cnblogs juejin oschina segmentfault",
    "国内智能助手": "doubao deepseek iflytek category-ai-cn",
    "手机、智能家居与运营商": "xiaomi huawei honor vivo oppo chinamobile chinaunicom chinatelecom",
    "游戏与社区": "bilibili-game mihoyo-cn taptap xiaoheihe tencent-games 4399",
    "资讯与常用服务": "36kr chinanews sohu phoenix ruanmei moji category-media-cn geolocation-cn",
}

# 大型综合分组只选目标产品系列。过滤条件仅筛选上游记录，不会生成关键词路由。
PRODUCTS = {
    "tencent-dev": r"weixin|weui",
    "bytedance": r"amemv|bdxigua|byted-static|bytegecko|bytegoofy|byteimg|bytescm|ecombdapi|ixigua|pstatp|snssdk|toutiao|zijie(api|cdn|img)|zj(byte|cdn)",
    "alibaba": r"1688|ali(img|pay)|damai|feizhu|fliggy|freshippo|goofish|quark|taobao|tb(cdn|\.)|tmall|xianyu",
    "aliyun": r"alicdn|alicloudccp|alipan",
    "jd": r"3\.cn|360buy|7fresh|baitiao|jd(?!cloud)|jingdong|jingxi",
    "tencent-games": r"wegame|lol\.|cfm\.|dnf\.",
    "category-ai-cn": r"bigmodel|chatglm|coze|kimi|moonshot|qianwen|tongyi|xfyun|xinghuo|yuanbao|zhipuai",
    "category-media-cn": r"10jqka|36kr|ithome|news\.cn|people\.|sspai|thepaper|xinhuanet|xuexi|zhangyue",
    "category-collaborate-cn": r"shimo\.|tower\.|yuque\.|xiumi\.|nlark\.",
    "kingsoft": r"ksosoft\.|kingsoft-office",
    "geolocation-cn": r"12306\.|abchina|airchina|appsimg|bosszhipin|ceair|chuimg|csair|iciba|maoyan|qunar|runoob|sspai|vip\.com|vipstatic|weather\.com\.cn|weidian|xiachufang|zhaopin|zhangyue|zhipin",
}
SKIP = re.compile(r"global|oversea|international|tiktok|aliexpress|(^|[-.])(boe|pre|dev|staging|test|beta|sandbox)[.-]|test[0-9]*\.|dns[-.0-9]|cloudrun|cloudfront|amazonaws|aliyuncs|myqcloud|bcebos|github\.io|gitee\.io|^hwad\.|^cmgadx\.|^91\.com$")
DOMAIN = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,24}")
PUBLIC_SUFFIXES = set("com.cn org.cn net.cn gov.cn edu.cn ac.cn cn.com com.hk".split())

# 以下主域名同时有带 @!cn 标记的子域名。只匹配主域名本身和常用业务分支。
# 例如保留微信、腾讯视频，避免 wetv.qq.com 和部分海外市场被上级域名覆盖。
SHARED = {
    "qq.com": "www weixin wx wxs wxapp.tc qzone docs mail map meeting v y music kg qun news im open connect game",
    "weibo.com": "www api m passport login video pic service",
    "mi.com": "www home api.io cn-ha.mqtt.io",
    "xiaomi.com": "www account home",
    "chinamobile.com": "www",
}


def revision(repo):
    return subprocess.check_output(
        ["git", "-C", repo, "log", "-1", "--format=%H %cs"], text=True
    ).strip().split()


def select(data, mainland):
    picked = {}
    overseas = set()
    for group, files in GROUPS.items():
        for name in files.split():
            for line in (data / name).read_text(encoding="utf-8").splitlines():
                entry = line.partition("#")[0].strip().lower().removeprefix("domain:")
                if "@!cn" in entry:
                    overseas.add(entry.split()[0].removeprefix("full:"))
                # 不转换 include、full、regexp、keyword 和带海外、广告、遥测等属性的条目。
                if not DOMAIN.fullmatch(entry) or entry in PUBLIC_SUFFIXES or SKIP.search(entry):
                    continue
                if name in PRODUCTS and not re.match(PRODUCTS[name], entry):
                    continue
                # 国内 DNS 清单省略 .cn。这里只放行具体服务域名。
                if entry.endswith(".cn") or entry in mainland:
                    picked.setdefault(entry, group)
    for base, labels in SHARED.items():
        if base in picked:
            for label in labels.split():
                picked[f"{label}.{base}"] = picked[base]
    # 去掉已被上级后缀覆盖的重复项，检查海外例外。
    broad = picked.keys() - SHARED.keys()
    for host in overseas:
        if host in picked or broad.intersection(suffixes(host)):
            raise ValueError(f"上游海外例外被覆盖，请复核 {host}")
    return {d: group for d, group in picked.items() if not broad.intersection(suffixes(d)[1:])}


def suffixes(name):
    labels = name.split(".")
    return [".".join(labels[i:]) for i in range(len(labels))]


def build(geo, dns):
    geo_rev, geo_date = revision(geo)
    dns_rev, dns_date = revision(dns)
    records = (dns / "accelerated-domains.china.conf").read_text(encoding="utf-8")
    mainland = {row.split("/")[1] for row in records.splitlines() if row.startswith("server=/")}
    domains = select(geo / "data", mainland)

    # 检查关键业务和误匹配。样例仅用于校验，不作为规则来源。
    for key in "weixin.qq.com dns.weixin.qq.com.cn qpic.cn amemv.com douyinpic.com snssdk.com zijieapi.com bytegecko.com ecombdapi.com xhscdn.com bilivideo.com taobao.com jd.com alipay.com amap.com 12306.cn feishu.cn".split():
        if key not in domains and not (domains.keys() - SHARED.keys()).intersection(suffixes(key)):
            raise ValueError(f"缺少关键服务 {key}")
    for key in "api.openai.com claude.ai gemini.google.com ggpht.cn youtube.com apple.com icloud.com cloudflare-dns.com tailscale.com ts.net tiktok.com github.com oracle.com".split():
        if domains.keys() & set(suffixes(key)):
            raise ValueError(f"意外覆盖 {key}")

    def loon_header(title, description, tags):
        return [
            "#!name = " + title,
            "#!desc = " + description,
            "#!author = robbit69",
            "#!homepage = https://github.com/robbit69/loon-plugins",
            "#!date = " + max(geo_date, dns_date),
            "#!tag = " + tags,
            "#!type = normal",
        ]

    name = "国内应用直连"
    desc = "微信、抖音、小红书、哔哩哔哩、购物和出行等服务直连，使用当前网络的系统 DNS。适合在中国大陆的可信网络上配合规则模式使用。"
    loon = loon_header(name, desc, "国内,直连,DNS")
    mac = loon_header(
        name + "（Mac）",
        "国内应用直连，沿用当前 Loon 配置的 DNS。适合在中国大陆配合规则模式使用。",
        "国内,直连,Mac",
    )
    mac.append("#!system = macOS")
    rocket = ["#!name=" + name, "#!desc=" + desc, "# https://github.com/robbit69/loon-plugins"]
    lines = [
        "",
        "# 由 tools/build_china_direct.py 生成。上游数据经过筛选、去重和格式转换。",
        "# https://github.com/v2fly/domain-list-community/tree/" + geo_rev,
        "# https://github.com/felixonmars/dnsmasq-china-list/tree/" + dns_rev,
        f"# {len(domains)} 个域名。混合地区服务只匹配指定分支和主域名本身。",
        "",
        "[Rule]",
        "# 微信的 IP 请求需同时匹配客户端标识和腾讯网络。",
        "AND,((USER-AGENT,MicroMessenger*),(IP-ASN,132203,no-resolve)),DIRECT",
        "AND,((USER-AGENT,WeChat*),(IP-ASN,132203,no-resolve)),DIRECT",
    ]
    hosts = ["", "[Host]", "# 域名本身和下级域名各写一条，随网络切换使用系统 DNS。"]
    for group in GROUPS:
        names = sorted(d for d, owner in domains.items() if owner == group)
        if not names:
            raise ValueError(f"空分组 {group}")
        lines.extend(["", "# " + group])
        hosts.extend(["", "# " + group])
        for name in names:
            kind = "DOMAIN" if name in SHARED else "DOMAIN-SUFFIX"
            lines.append(f"{kind},{name},DIRECT")
            hosts.append(f"{name} = server:system")
            if name not in SHARED:
                hosts.append(f"*.{name} = server:system")
    licenses = []
    for repo in (geo, dns):
        licenses.append("")
        licenses.extend("# " + s if s else "#" for s in (repo / "LICENSE").read_text(encoding="utf-8").splitlines())
    # Mac 的系统 DNS 不可达时，强制 server:system 会让直连请求超时。
    return {
        "ChinaDirect.lpx": "\n".join(loon + lines + hosts + licenses) + "\n",
        "ChinaDirect-Mac.lpx": "\n".join(mac + lines + licenses) + "\n",
        "ChinaDirect.module": "\n".join(rocket + lines + hosts + licenses) + "\n",
    }


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("用法：python3 tools/build_china_direct.py <domain-list-community> <dnsmasq-china-list>")
    for filename, content in build(Path(sys.argv[1]), Path(sys.argv[2])).items():
        output = Path(__file__).resolve().parents[1] / filename
        output.write_text(content, encoding="utf-8")
        print(filename, content.count("DOMAIN-SUFFIX,") + content.count("DOMAIN,"), "个域名")
