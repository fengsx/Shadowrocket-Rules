#!/usr/bin/env python3
# 验证 Shadowrocket 配置引用、定制覆盖和可选的远程规则可用性。
from __future__ import annotations
import argparse
import re
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / 'Shadowrocket.conf'

def parse_sections(text: str) -> dict[str, list[tuple[int, str]]]:
    sections = {}
    current = None
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if line.startswith('[') and line.endswith(']'):
            current = line[1:-1]
            sections[current] = []
        elif current and line and not line.startswith('#'):
            sections[current].append((number, line))
    return sections

def check_online(url: str) -> None:
    last_error = None
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(request, timeout=20) as response:
                if response.status == 200:
                    return
                last_error = RuntimeError(f'HTTP {response.status}')
        except Exception as exc:
            last_error = exc
        time.sleep(attempt + 1)
    raise RuntimeError(f'远程规则不可用：{url}: {last_error}')

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--online', action='store_true')
    args = parser.parse_args()
    text = CONFIG.read_text()
    if '<<<<<<<' in text or '>>>>>>>' in text:
        raise RuntimeError('配置中残留 Git 冲突标记')
    if re.search(r'(?m)^update-url\s*=', text):
        raise RuntimeError('Shadowrocket 主配置不应包含 update-url，以免重置 WLOC/MITM/CA 状态')
    if 'sub.qor.com.cn' in text:
        raise RuntimeError('配置仍依赖已废弃的 sub.qor.com.cn')
    if 'cdn.jsdmirror.com/gh/fengsx/Shadowrocket-Rules@main' in text:
        raise RuntimeError('权威 Shadowrocket 配置不应写死 JSDMirror')
    sections = parse_sections(text)
    required = {'General','Proxy','Proxy Group','Rule','Host','URL Rewrite','MITM'}
    missing = required - sections.keys()
    if missing:
        raise RuntimeError(f'缺少配置段：{sorted(missing)}')
    groups = {'DIRECT','PROXY','REJECT'}
    for _, line in sections['Proxy Group']:
        if '=' in line:
            groups.add(line.split('=',1)[0].strip())
    unknown=[]
    for number,line in sections['Rule']:
        if ',' not in line:
            continue
        parts=[item.strip() for item in line.split(',')]
        policy=parts[-2] if parts[-1]=='no-resolve' else parts[-1]
        if policy not in groups:
            unknown.append((number,policy))
    if unknown:
        raise RuntimeError(f'存在未知策略引用：{unknown}')
    expected=[
        'dns-server = https://cloudflare-dns.com/dns-query#proxy',
        'fallback-dns-server = https://dns.google/dns-query#proxy',
        'proxy-dns-server = https://dns.alidns.com/dns-query',
        'dns-fallback-system = false',
        'dns-direct-system = true',
        'dns-direct-fallback-proxy = false',
        'ipv6 = false',
        'prefer-ipv6 = false',
        'block-quic = all-proxy',
        'httpdns-api.aliyuncs.com,DIRECT',
        'httpdns.volcengineapi.com,DIRECT',
        'BlockHttpDNS.list,🧱 DNS 防泄露',
        'ApplePush.list,🍎 苹果推送',
        'Apple.list,🍏 苹果服务',
        'China.list,🔒 国内服务',
        'GEOIP,CN,🔒 国内服务',
        'FINAL,DIRECT',
        'DOMAIN-SUFFIX,getapril.com,🇺🇸 美国节点',
        'Mailcom-US.list,🇺🇸 美国节点',
        'US-Apps.list,💵 美国金融',
        'FSM-HK.list,💳 香港金融',
        'UK-Finance.list,💷 英国金融',
        'DOMAIN-SUFFIX,qoder.com,DIRECT',
        'DOMAIN-SUFFIX,qoder.cn,DIRECT',
        'DOMAIN-SUFFIX,qoder.com.cn,DIRECT',
        'DOMAIN-SUFFIX,qoder.ai,DIRECT',
        'DOMAIN-SUFFIX,qoder.sh,DIRECT',
        'DOMAIN-SUFFIX,qoderwork.com,DIRECT',
        'DOMAIN-SUFFIX,qoderwork.ai,DIRECT',
        'DOMAIN-SUFFIX,qoder-ide.oss-accelerate.aliyuncs.com,DIRECT',
        'DOMAIN-SUFFIX,mdpi.com,📚 学术网站',
        'DOMAIN-SUFFIX,mdpi-res.com,📚 学术网站',
        'DOMAIN-SUFFIX,preprints.org,📚 学术网站',
        'DOMAIN-SUFFIX,sciprofiles.com,📚 学术网站',
        'DOMAIN-SUFFIX,scilit.com,📚 学术网站',
        'DOMAIN-SUFFIX,ethenapay-api.co,🇭🇰 香港节点',
        'DOMAIN-SUFFIX,ethenapay.co,🇭🇰 香港节点',
        'DOMAIN,pay.ethena.fi,🇭🇰 香港节点',
        'DOMAIN-SUFFIX,worldfirst.com.cn,🔒 国内服务',
        '🏠 家宽节点 = url-test',
        '📚 学术网站 = select,🏠 家宽节点',
        '🤖 AI 服务 = fallback,🇺🇸 美国住宅,🇺🇸 美国普通,REJECT',
        '💵 美国金融 = fallback,🇺🇸 美国住宅,🇺🇸 美国普通,REJECT',
        '💳 香港金融 = fallback,🇭🇰 香港家宽,🇭🇰 香港普通,REJECT',
        '🇺🇸 美国住宅 = url-test',
        '🇬🇧 英国住宅 = url-test',
        '🇺🇸 美国普通 = url-test',
        '🇬🇧 英国普通 = url-test',
        '💷 英国金融 = fallback,🇬🇧 英国普通,REJECT',
        'Ⓜ️ 微软服务 = select,🚀 节点选择,PROXY,DIRECT,REJECT',
        '📮 微软邮箱 = select,DIRECT,🚀 节点选择,PROXY,REJECT,policy-select-name=DIRECT',
        '🏦 汇丰香港 = select,🇭🇰 香港节点,DIRECT',
        '🏦 香港银行 = select,🇭🇰 香港节点,DIRECT',
        '剩余流量|距离下次重置|套餐到期|官网|节点版本|客户端很旧',
        '🇺🇸 美国节点 = url-test',
        'Apple-HK.list,🇭🇰 香港节点',
        '🌐 社交媒体 = url-test',
        'Twitter-US.list,🌐 社交媒体',
        'Facebook/Facebook.list,🌐 社交媒体',
        'Instagram/Instagram.list,🌐 社交媒体',
        'Threads/Threads.list,🌐 社交媒体',
        '🇬🇧|英国|UK|London|LHR|🇰🇷|韩国|KR|Korea|ICN|SEL',
    ]
    absent=[item for item in expected if item not in text]
    if absent:
        raise RuntimeError(f'缺少预期规则：{absent}')
    for forbidden in ['# CODEX-BEGIN WLOC', 'Apple WLOC = type=http-response', 'WLOC Settings = type=http-request', 'enable = true']:
        if forbidden in text:
            raise RuntimeError(f'Shadowrocket 主配置仍内嵌 WLOC/MITM 状态：{forbidden}')
    mitm_body = text.split('[MITM]', 1)[1]
    for host in ['gs-loc.apple.com', 'gs-loc-cn.apple.com', 'gsp-ssl.ls.apple.com', 'bluedot.is.autonavi.com']:
        if host in mitm_body:
            raise RuntimeError(f'Shadowrocket 主配置仍内嵌 WLOC MITM 域名：{host}')
    apple_hk = (ROOT / 'Apple-HK.list').read_text()
    for item in ['getsupport.apple.com', 'support.apple.com']:
        if item not in apple_hk:
            raise RuntimeError(f'Apple-HK.list 缺少域名：{item}')
    twitter_us = (ROOT / 'Twitter-US.list').read_text()
    for item in ['twitter.com', 'x.com', 'twimg.com', 'twimg.com.cdn.cloudflare.net', 'twitter.com.cdn.cloudflare.net', 't.co']:
        if item not in twitter_us:
            raise RuntimeError(f'Twitter-US.list 缺少域名：{item}')
    us_apps = (ROOT / 'US-Apps.list').read_text()
    for item in ['interactivebrokers.com', 'interactivebrokers.com.hk', 'ibkr.com', 'pangeamoneytransfer.com', 'foldapp.com', 'creditkarma.com', 'capitaloneshopping.com', 'revolut.com', 'lemfi.com', 'lemfiapp.com']:
        if item not in us_apps:
            raise RuntimeError(f'US-Apps.list 缺少盈透域名：{item}')
    fsm_hk = (ROOT / 'FSM-HK.list').read_text().splitlines()
    for item in ['DOMAIN-SUFFIX,fsmglobal.hk', 'DOMAIN-SUFFIX,fsmone.com.hk', 'DOMAIN-SUFFIX,fundsupermart.com.hk']:
        if item not in fsm_hk:
            raise RuntimeError(f'FSM-HK.list 缺少香港域名：{item}')
    mailcom_us = (ROOT / 'Mailcom-US.list').read_text().splitlines()
    for item in [
        'DOMAIN-SUFFIX,mail.com', 'DOMAIN-SUFFIX,email.com',
        'DOMAIN-SUFFIX,usa.com', 'DOMAIN-SUFFIX,post.com',
    ]:
        if item not in mailcom_us:
            raise RuntimeError(f'Mailcom-US.list 缺少 Mail.com 域名：{item}')
    hk_banks = (ROOT / 'HK_Banks_Direct.list').read_text().splitlines()
    for item in [
        'DOMAIN-SUFFIX,sosimhk.com', 'DOMAIN-SUFFIX,sosim.hk',
        'DOMAIN-KEYWORD,cuniq', 'DOMAIN-SUFFIX,cuniq.com',
    ]:
        if item not in hk_banks:
            raise RuntimeError(f'HK_Banks_Direct.list 缺少香港金融应用域名：{item}')
    uk_finance = (ROOT / 'UK-Finance.list').read_text().splitlines()
    for item in [
        'DOMAIN-SUFFIX,worldfirst.com', 'DOMAIN-SUFFIX,yonder.com', 'DOMAIN-SUFFIX,uphold.com',
        'DOMAIN-KEYWORD,riamoneytransfer', 'DOMAIN-SUFFIX,riamoneytransfer.com',
        'DOMAIN-SUFFIX,zilch.com', 'DOMAIN-SUFFIX,payzilch.com', 'DOMAIN-SUFFIX,payzilch.co.uk',
        'DOMAIN-KEYWORD,bunq', 'DOMAIN-SUFFIX,bunq.com',
        'DOMAIN-KEYWORD,taptapsend', 'DOMAIN-SUFFIX,taptapsend.com',
        'DOMAIN-SUFFIX,nala.com',
    ]:
        if item not in uk_finance:
            raise RuntimeError(f'UK-Finance.list 缺少英国金融域名：{item}')
    for item in ['DOMAIN-KEYWORD,worldfirst', 'DOMAIN-SUFFIX,worldfirst.com.cn', 'DOMAIN-SUFFIX,lebara.co.uk']:
        if item in uk_finance:
            raise RuntimeError(f'UK-Finance.list 不应包含直连或中国站规则：{item}')
    for item in ['DOMAIN-SUFFIX,lemfi.com', 'DOMAIN-SUFFIX,lemfiapp.com']:
        if item in uk_finance:
            raise RuntimeError(f'UK-Finance.list 不应继续包含 LemFi：{item}')
    if re.search(r'(?m)^🐟 漏网之鱼\s*=', text):
        raise RuntimeError('国内优先模式不应保留可切换的旧兜底策略组')
    for group in ['💵 美国金融', '💷 英国金融']:
        line = next(line for _, line in sections['Proxy Group'] if line.startswith(group + ' ='))
        if ',DIRECT' in line or ',PROXY' in line or not ',REJECT' in line:
            raise RuntimeError(f'严格金融策略不得回退普通代理或直连，且必须失败关闭：{line}')
    if 'DOMAIN-SUFFIX,uk,🇬🇧 英国节点' in text:
        raise RuntimeError('不应按整个 .uk 后缀统一代理')
    redundant_direct_rules = [
        'DOMAIN-SUFFIX,lebara.co.uk,DIRECT',
        'DOMAIN-SUFFIX,voxi.co.uk,DIRECT',
        'DOMAIN-SUFFIX,xiaohongshu.com,🔒 国内服务',
        'DOMAIN-SUFFIX,xhscdn.com,🔒 国内服务',
        'DOMAIN-SUFFIX,xhscdn.net,🔒 国内服务',
        'WeChat/WeChat.list,DIRECT',
        'DOMAIN-SUFFIX,mxbc.net,🔒 国内服务',
    ]
    for item in redundant_direct_rules:
        if item in text:
            raise RuntimeError(f'黑名单模式不应重复维护国内直连补丁：{item}')
    mail_rules = (ROOT / 'Mail.list').read_text().splitlines()
    for item in ['DOMAIN,mail.google.com', 'DOMAIN-SUFFIX,gmail.com']:
        if item not in mail_rules:
            raise RuntimeError(f'Mail.list 缺少 Gmail 网页规则：{item}')
    for line in text.splitlines():
        if ' = url-test,' in line and not line.startswith('🌐 社交媒体 ='):
            if 'interval=300' not in line or 'tolerance=50' not in line:
                raise RuntimeError(f'自动测速组参数未统一：{line}')
    httpdns_exception = text.index('DOMAIN,httpdns-api.aliyuncs.com,DIRECT')
    httpdns_block = text.index('BlockHttpDNS.list,🧱 DNS 防泄露')
    us_finance_rule = text.index('US-Apps.list,💵 美国金融')
    uk_finance_rule = text.index('UK-Finance.list,💷 英国金融')
    global_rule = text.index('/Global/Global.list,🌍 非中国')
    ntp_exception = text.index('DOMAIN,cn.pool.ntp.org,DIRECT')
    hk_broker_rule = text.index('HK_Broker.list,📈 券商服务')
    if not ntp_exception < hk_broker_rule:
        raise RuntimeError('中国时间同步直连规则顺序错误')
    microsoft_mail_rule = text.index('DOMAIN-SUFFIX,outlook.com,📮 微软邮箱')
    if 'DOMAIN-SUFFIX,msn.com,📮 微软邮箱' not in text:
        raise RuntimeError('缺少 MSN 邮箱直连规则')
    generic_mail_rule = text.index('Mail.list,📧 邮件服务')
    microsoft_rule = text.index('Microsoft.list,Ⓜ️ 微软服务')
    apple_rule = text.index('Apple.list,🍏 苹果服务')
    wloc_rule = text.index('DOMAIN,gs-loc.apple.com,📍 WLOC 定位')
    if not httpdns_exception < httpdns_block or not wloc_rule < apple_rule or not max(us_finance_rule, uk_finance_rule) < global_rule or not microsoft_mail_rule < min(generic_mail_rule, microsoft_rule):
        raise RuntimeError('HTTPDNS、WLOC、严格金融或微软邮箱规则顺序错误')
    urls=set()
    for _,line in sections['Rule']:
        match=re.search(r'https://[^,]+',line)
        if match:
            urls.add(match.group(0))
    if args.online:
        for url in sorted(urls):
            check_online(url)
    artifacts = {
        ROOT / 'dist/merlinclash-fengsx.yaml': 'FENGSX-MERLIN-TEMPLATE-V3',
        ROOT / 'dist/clash-fengsx-rules.yaml': 'FENGSX-CLASH-RULE-SCHEME-V1',
    }
    for path, marker in artifacts.items():
        content = path.read_text()
        if marker not in content:
            raise RuntimeError(f'发布产物缺少标记：{path.name}')
        if 'sub.qor.com.cn' in content:
            raise RuntimeError(f'发布产物仍依赖 sub.qor.com.cn：{path.name}')
        if 'cdn.jsdmirror.com/gh/fengsx/Shadowrocket-Rules@main' not in content:
            raise RuntimeError(f'权威产物缺少 JSDMirror：{path.name}')
        if 'raw.githubusercontent.com/' in content:
            raise RuntimeError(f'权威产物仍使用 GitHub Raw：{path.name}')
        if '    interval: 21600' in content:
            raise RuntimeError(f'发布产物仍使用 6 小时规则刷新周期：{path.name}')
        if '    interval: 86400' not in content:
            raise RuntimeError(f'发布产物缺少每日规则刷新周期：{path.name}')
    if 'FENGSX-NodeEndpoints' in (ROOT / 'dist/clash-fengsx-rules.yaml').read_text():
        raise RuntimeError('通用 Clash 规则不应包含 MerlinClash 本地端点提供器')
    router_sync = (ROOT / 'router/fengsx_merlin_sync.sh').read_text()
    daily_cron = "cru a FENGSX_MERLIN_SYNC '17 4 * * * /jffs/scripts/fengsx-merlin-sync cron'"
    if daily_cron not in router_sync:
        raise RuntimeError('路由器同步脚本缺少每天 04:17 的定时任务')
    if '17 */6 * * *' in router_sync:
        raise RuntimeError('路由器同步脚本仍包含每 6 小时定时任务')
    if "DOMAIN-SUFFIX,outlook.com'" not in router_sync:
        raise RuntimeError('路由器同步脚本缺少无空格的微软邮箱模板校验')
    if "grep -q 'DOMAIN-SUFFIX,outlook.com' \"$tmp\"" not in router_sync:
        raise RuntimeError('路由器同步脚本缺少自更新邮箱规则完整性校验')
    suffix=f'，远程规则={len(urls)}' if args.online else ''
    print(f'验证通过：配置段={len(sections)}，策略组={len(groups)-3}，规则={len(sections["Rule"])}{suffix}')

if __name__ == '__main__':
    main()
