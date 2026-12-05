#!/usr/bin/env python3
# 在上游合并结果上重新应用 fengsx 的确定性定制。
from __future__ import annotations
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / 'Shadowrocket.conf'
MAIL_LIST = ROOT / 'Mail.list'
GMAIL_WEB_RULES = ('DOMAIN,mail.google.com', 'DOMAIN-SUFFIX,gmail.com')
FORK_RAW = 'https://raw.githubusercontent.com/fengsx/Shadowrocket-Rules/refs/heads/main'
LEGACY_FORK_RAW = 'https://raw.githubusercontent.com/fengsx/Shadowrocket-Rules/main'
UPSTREAM_RAW = 'https://raw.githubusercontent.com/LingJingMaster/Shadowrocket-Rules/refs/heads/main'
UK_GROUP = '🇬🇧 英国节点 = url-test,url=http://www.gstatic.com/generate_204,interval=600,tolerance=0,timeout=5,policy-regex-filter=🇬🇧|英国|UK|London|LHR'
KR_GROUP = '🇰🇷 韩国节点 = url-test,url=http://www.gstatic.com/generate_204,interval=600,tolerance=0,timeout=5,policy-regex-filter=🇰🇷|韩国|KR|Korea|ICN|SEL'
OTHER_GROUP = '🌐 其他节点 = url-test,url=http://www.gstatic.com/generate_204,interval=600,tolerance=0,timeout=5,policy-regex-filter=^(?!.*(?:剩余流量|距离下次重置|套餐到期|官网|节点版本|客户端很旧))((?!(🇭🇰|HK|Hong|hong|香港|深港|沪港|京港|港|🇹🇼|TW|TWN|Taiwan|Taipei|taiwan|台湾|台灣|台北|台中|新北|彰化|🇯🇵|JP|Japan|japan|Tokyo|tokyo|日本|东京|大阪|🇺🇸|US|USA|America|america|United States|美国|凤凰城|洛杉矶|西雅图|芝加哥|纽约|沪美|美|🇬🇧|英国|UK|London|LHR|🇰🇷|韩国|KR|Korea|ICN|SEL)).)*$'
HK_RESIDENTIAL_GROUP = '🇭🇰 香港家宽 = url-test,url=http://www.gstatic.com/generate_204,interval=300,tolerance=0,timeout=5,policy-regex-filter=(?=.*(?:🇭🇰|HK|Hong|hong|香港|深港|沪港|京港|港))(?=.*(?:家宽|住宅|resident|Resident|RESIDENT|residential|Residential|RESIDENTIAL|home[ _-]*broadband|Home[ _-]*Broadband|HOME[ _-]*BROADBAND))'
HK_REGULAR_GROUP = '🇭🇰 香港普通 = url-test,url=http://www.gstatic.com/generate_204,interval=300,tolerance=0,timeout=5,policy-regex-filter=^(?=.*(?:🇭🇰|HK|Hong|hong|香港|深港|沪港|京港|港))(?!.*(?:家宽|住宅|resident|Resident|RESIDENT|residential|Residential|RESIDENTIAL|home[ _-]*broadband|Home[ _-]*Broadband|HOME[ _-]*BROADBAND)).*$'
HK_FINANCE_GROUP = '💳 香港金融 = fallback,🇭🇰 香港家宽,🇭🇰 香港普通,REJECT,url=http://www.gstatic.com/generate_204,interval=300,timeout=5'
US_RESIDENTIAL_GROUP = '🇺🇸 美国住宅 = url-test,url=https://chatgpt.com/cdn-cgi/trace,interval=300,tolerance=0,timeout=5,policy-regex-filter=(?=.*(?:🇺🇸|US|USA|America|United States|美国|凤凰城|洛杉矶|西雅图|芝加哥|纽约))(?=.*(?:家宽|住宅|resident|Resident|RESIDENT|residential|Residential|RESIDENTIAL|home[ _-]*broadband|Home[ _-]*Broadband|HOME[ _-]*BROADBAND))'
UK_RESIDENTIAL_GROUP = '🇬🇧 英国住宅 = url-test,url=http://www.gstatic.com/generate_204,interval=600,tolerance=0,timeout=5,policy-regex-filter=(?=.*(?:🇬🇧|英国|UK|London|LHR))(?=.*(?:家宽|住宅|resident|Resident|RESIDENT|residential|Residential|RESIDENTIAL|home[ _-]*broadband|Home[ _-]*Broadband|HOME[ _-]*BROADBAND))'
US_REGULAR_GROUP = '🇺🇸 美国普通 = url-test,url=https://chatgpt.com/cdn-cgi/trace,interval=300,tolerance=0,timeout=5,policy-regex-filter=^(?=.*(?:🇺🇸|US|USA|America|United States|美国|凤凰城|洛杉矶|西雅图|芝加哥|纽约))(?!.*(?:家宽|住宅|resident|Resident|RESIDENT|residential|Residential|RESIDENTIAL|home[ _-]*broadband|Home[ _-]*Broadband|HOME[ _-]*BROADBAND)).*$'
UK_REGULAR_GROUP = '🇬🇧 英国普通 = url-test,url=http://www.gstatic.com/generate_204,interval=600,tolerance=0,timeout=5,policy-regex-filter=^(?=.*(?:🇬🇧|英国|UK|London|LHR))(?!.*(?:家宽|住宅|resident|Resident|RESIDENT|residential|Residential|RESIDENTIAL|home[ _-]*broadband|Home[ _-]*Broadband|HOME[ _-]*BROADBAND)).*$'
AI_GROUP = '🤖 AI 服务 = fallback,🇺🇸 美国住宅,🇺🇸 美国普通,REJECT,url=https://chatgpt.com/cdn-cgi/trace,interval=300,timeout=5'
US_FINANCE_GROUP = '💵 美国金融 = fallback,🇺🇸 美国住宅,🇺🇸 美国普通,REJECT,url=http://www.gstatic.com/generate_204,interval=300,timeout=5'
UK_FINANCE_GROUP = '💷 英国金融 = fallback,🇬🇧 英国普通,REJECT,url=http://www.gstatic.com/generate_204,interval=300,timeout=5'
WLOC_GROUP = '📍 WLOC 定位 = select,DIRECT,🚀 节点选择,PROXY,REJECT,policy-select-name=DIRECT'
DNS_GROUP = '🧱 DNS 防泄露 = select,REJECT,🚀 节点选择,DIRECT,policy-select-name=REJECT'
HOME_BROADBAND_GROUP = '🏠 家宽节点 = url-test,url=http://www.gstatic.com/generate_204,interval=600,tolerance=80,timeout=5,policy-regex-filter=家宽|住宅|resident|Resident|RESIDENT|residential|Residential|RESIDENTIAL|home[ _-]*broadband|Home[ _-]*Broadband|HOME[ _-]*BROADBAND'
ACADEMIC_GROUP = '📚 学术网站 = select,🏠 家宽节点,🇭🇰 香港节点,🇺🇸 美国住宅,🇯🇵 日本节点,🇰🇷 韩国节点,DIRECT,REJECT,policy-select-name=🏠 家宽节点'
GOOGLE_GROUP = '🔍 谷歌服务 = select,🇺🇸 美国节点,REJECT,policy-select-name=🇺🇸 美国节点'
SOCIAL_MEDIA_GROUP = '🌐 社交媒体 = url-test,url=http://www.gstatic.com/generate_204,interval=600,tolerance=300,timeout=5,policy-regex-filter=(?:🇺🇸|US|USA|America|United States|美国|凤凰城|洛杉矶|西雅图|芝加哥|纽约)'
MAIL_GROUP = '📧 邮件服务 = url-test,🇯🇵 日本节点,🇭🇰 香港节点,🇺🇸 美国节点,🇬🇧 英国节点,🇰🇷 韩国节点,🌐 其他节点,url=http://www.gstatic.com/generate_204,interval=300,tolerance=50,timeout=5'
MICROSOFT_GROUP = 'Ⓜ️ 微软服务 = select,🚀 节点选择,PROXY,DIRECT,REJECT'
MICROSOFT_MAIL_GROUP = '📮 微软邮箱 = select,DIRECT,🚀 节点选择,PROXY,REJECT,policy-select-name=DIRECT'
GENERAL_SETTINGS = {
    'dns-server': 'https://cloudflare-dns.com/dns-query#proxy',
    'fallback-dns-server': 'https://dns.google/dns-query#proxy',
    'proxy-dns-server': 'https://dns.alidns.com/dns-query',
    'ipv6': 'false',
    'prefer-ipv6': 'false',
    'dns-fallback-system': 'false',
    'dns-direct-system': 'true',
    'dns-direct-fallback-proxy': 'false',
    'hijack-dns': '8.8.8.8:53,8.8.4.4:53,1.1.1.1:53,1.0.0.1:53,9.9.9.9:53,208.67.222.222:53,208.67.220.220:53,223.5.5.5:53,223.6.6.6:53,119.29.29.29:53,114.114.114.114:53',
    'block-quic': 'all-proxy',
}
PERSONAL_BLOCK = f'''# CODEX-BEGIN PERSONAL POLICIES
# Qoder / QoderWork 官方站、API、更新下载与工作区域名全部直连。
DOMAIN-SUFFIX,qoder.com,DIRECT
DOMAIN-SUFFIX,qoder.cn,DIRECT
DOMAIN-SUFFIX,qoder.com.cn,DIRECT
DOMAIN-SUFFIX,qoder.ai,DIRECT
DOMAIN-SUFFIX,qoder.sh,DIRECT
DOMAIN-SUFFIX,qoderwork.com,DIRECT
DOMAIN-SUFFIX,qoderwork.ai,DIRECT
DOMAIN-SUFFIX,qoder-ide.oss-accelerate.aliyuncs.com,DIRECT
DOMAIN-SUFFIX,mdpi.com,📚 学术网站
DOMAIN-SUFFIX,mdpi-res.com,📚 学术网站
DOMAIN-SUFFIX,preprints.org,📚 学术网站
DOMAIN-SUFFIX,sciprofiles.com,📚 学术网站
DOMAIN-SUFFIX,scilit.com,📚 学术网站
DOMAIN-SUFFIX,ethenapay-api.co,🇭🇰 香港节点
DOMAIN-SUFFIX,ethenapay.co,🇭🇰 香港节点
DOMAIN,pay.ethena.fi,🇭🇰 香港节点
# 万里汇中国站使用国内直连，必须位于 WorldFirst 国际站规则之前。
DOMAIN-SUFFIX,worldfirst.com.cn,🔒 国内服务
# April 报税服务使用美国节点。
DOMAIN-SUFFIX,getapril.com,🇺🇸 美国节点
# 中国时间同步必须直连，避免被香港券商规则提前匹配。
DOMAIN,cn.pool.ntp.org,DIRECT
# 微软邮箱先于通用邮件与微软规则匹配，避免 Outlook/MSN 被自动节点抢占。
DOMAIN-SUFFIX,outlook.com,📮 微软邮箱
DOMAIN-SUFFIX,office365.com,📮 微软邮箱
DOMAIN-SUFFIX,hotmail.com,📮 微软邮箱
DOMAIN-SUFFIX,msn.com,📮 微软邮箱
DOMAIN,login.live.com,📮 微软邮箱
DOMAIN-SUFFIX,mira.tm.svc.cloud.microsoft,📮 微软邮箱
RULE-SET,{FORK_RAW}/Mailcom-US.list,🇺🇸 美国节点
DOMAIN-SUFFIX,myequifax.com,🇺🇸 美国节点
DOMAIN-SUFFIX,rakuten.com,🇺🇸 美国节点
RULE-SET,{FORK_RAW}/US-Apps.list,💵 美国金融
RULE-SET,{FORK_RAW}/UK-Finance.list,💷 英国金融
RULE-SET,{FORK_RAW}/FSM-HK.list,💳 香港金融
# SoSIM、MyCUniq 与八达通直接使用香港节点，避免为少量域名增加远程规则依赖。
DOMAIN-SUFFIX,sosimhk.com,🇭🇰 香港节点
DOMAIN-SUFFIX,cuniq.com,🇭🇰 香港节点
DOMAIN-SUFFIX,octopus.com.hk,🇭🇰 香港节点
DOMAIN-SUFFIX,octopuscards.com,🇭🇰 香港节点
DOMAIN,wloc.qor.com.cn,DIRECT
DOMAIN-SUFFIX,fengsx.workers.dev,DIRECT
# WLOC 请求必须进入 WLOC 策略组，避免完整配置更新后策略组存在但从未命中。
DOMAIN,gs-loc.apple.com,📍 WLOC 定位
DOMAIN,gs-loc-cn.apple.com,📍 WLOC 定位
DOMAIN,gsp-ssl.ls.apple.com,📍 WLOC 定位
DOMAIN,bluedot.is.autonavi.com,📍 WLOC 定位
DOMAIN,bluedot.is.autonavi.com.gds.alibabadns.com,📍 WLOC 定位

# Apple 支持与 Twitter / X 使用独立远程规则集；更新域名时不替换完整配置。
RULE-SET,{FORK_RAW}/Apple-HK.list,🇭🇰 香港节点
RULE-SET,{FORK_RAW}/Twitter-US.list,🌐 社交媒体
RULE-SET,https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Shadowrocket/Facebook/Facebook.list,🌐 社交媒体
RULE-SET,https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Shadowrocket/Instagram/Instagram.list,🌐 社交媒体
RULE-SET,https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Shadowrocket/Threads/Threads.list,🌐 社交媒体

# 国内 App 的 HTTPDNS 兼容例外必须位于通用拦截规则之前。
DOMAIN,dns.jd.com,DIRECT
DOMAIN,dns.weibo.cn,DIRECT
DOMAIN,dns.weixin.qq.com,DIRECT
DOMAIN,dns.weixin.qq.com.cn,DIRECT
DOMAIN,httpdns-api.aliyuncs.com,DIRECT
DOMAIN,httpdns-sc.aliyuncs.com,DIRECT
DOMAIN,httpdns.alicdn.com,DIRECT
DOMAIN,httpdns.bilivideo.com,DIRECT
DOMAIN,httpdns.c.cdnhwc2.com,DIRECT
DOMAIN,httpdns.meituan.com,DIRECT
DOMAIN,httpdns.music.163.com,DIRECT
DOMAIN,httpdns.n.netease.com,DIRECT
DOMAIN,httpdns.push.oppomobile.com,DIRECT
DOMAIN,httpdns.volcengineapi.com,DIRECT
DOMAIN,httpdns.yunxindns.com,DIRECT
DOMAIN,lofter.httpdns.c.163.com,DIRECT
DOMAIN,music.httpdns.c.163.com,DIRECT
DOMAIN-SUFFIX,httpdns.baidu.com,DIRECT
DOMAIN-SUFFIX,httpdns.baidubce.com,DIRECT
DOMAIN-SUFFIX,httpsdns.baidu.com,DIRECT
RULE-SET,https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Shadowrocket/BlockHttpDNS/BlockHttpDNS.list,🧱 DNS 防泄露
# CODEX-END PERSONAL POLICIES'''
WLOC_HOSTS = ['gs-loc.apple.com', 'gs-loc-cn.apple.com', 'gsp-ssl.ls.apple.com', 'bluedot.is.autonavi.com', 'bluedot.is.autonavi.com.gds.alibabadns.com']

def replace_managed(text: str, begin: str, end: str, block: str, anchor: str) -> str:
    pattern = re.compile(re.escape(begin) + r'.*?' + re.escape(end), re.DOTALL)
    if pattern.search(text):
        return pattern.sub(block, text, count=1)
    if anchor not in text:
        raise RuntimeError(f'缺少插入锚点：{anchor}')
    return text.replace(anchor, anchor + block + '\n\n', 1)

def remove_managed(text: str, begin: str, end: str) -> str:
    pattern = re.compile(re.escape(begin) + r'.*?' + re.escape(end) + r'\n*', re.DOTALL)
    return pattern.sub('', text, count=1)

def ensure_group_line(text: str, prefix: str, line: str, anchor_prefix: str) -> str:
    pattern = re.compile(rf'(?m)^{re.escape(prefix)}.*$')
    if pattern.search(text):
        return pattern.sub(line, text, count=1)
    anchor = re.search(rf'(?m)^{re.escape(anchor_prefix)}.*$', text)
    if not anchor:
        raise RuntimeError(f'缺少策略组锚点：{anchor_prefix}')
    return text[:anchor.end()] + '\n' + line + text[anchor.end():]

def ensure_general_setting(text: str, key: str, value: str) -> str:
    line = f'{key} = {value}'
    pattern = re.compile(rf'(?m)^{re.escape(key)}\s*=.*$')
    if pattern.search(text):
        return pattern.sub(line, text, count=1)
    if '[Proxy]' not in text:
        raise RuntimeError('缺少配置段：[Proxy]')
    return text.replace('[Proxy]', line + '\n\n[Proxy]', 1)

def normalize_auto_test_groups(text: str) -> str:
    lines = []
    for line in text.splitlines():
        if ' = url-test,' in line and not line.startswith('🌐 社交媒体 ='):
            line = re.sub(r'interval=\d+', 'interval=300', line)
            line = re.sub(r'tolerance=\d+', 'tolerance=50', line)
        lines.append(line)
    return '\n'.join(lines) + ('\n' if text.endswith('\n') else '')

def ensure_gmail_web_rules() -> None:
    text = MAIL_LIST.read_text()
    missing = [rule for rule in GMAIL_WEB_RULES if rule not in text.splitlines()]
    if missing:
        anchor = '# Gmail\n'
        if anchor not in text:
            raise RuntimeError('Mail.list 缺少 Gmail 插入锚点')
        text = text.replace(anchor, anchor + '\n'.join(missing) + '\n', 1)
    domain_count = len(re.findall(r'(?m)^DOMAIN,', text))
    suffix_count = len(re.findall(r'(?m)^DOMAIN-SUFFIX,', text))
    text = re.sub(r'(?m)^# DESC:.*$', '# DESC: Webmail and mail transport endpoints', text, count=1)
    text = re.sub(r'(?m)^# DOMAIN:.*$', f'# DOMAIN: {domain_count}', text, count=1)
    text = re.sub(r'(?m)^# DOMAIN-SUFFIX:.*$', f'# DOMAIN-SUFFIX: {suffix_count}', text, count=1)
    text = re.sub(r'(?m)^# TOTAL:.*$', f'# TOTAL: {domain_count + suffix_count}', text, count=1)
    MAIL_LIST.write_text(text)

def main() -> None:
    text = CONFIG.read_text()
    if '[Proxy Group]' not in text or '[Rule]' not in text:
        raise RuntimeError('Shadowrocket 配置缺少必要段落')
    text = text.replace(UPSTREAM_RAW, FORK_RAW)
    text = text.replace(LEGACY_FORK_RAW, FORK_RAW)
    text = text.replace('https://sub.qor.com.cn/rules/', FORK_RAW + '/')
    # 完整配置更新会重置本机 WLOC 模块、MITM 状态或 CA 关联，因此禁止主配置自更新。
    text = re.sub(r'(?m)^update-url\s*=.*\n?', '', text)
    for key, value in GENERAL_SETTINGS.items():
        text = ensure_general_setting(text, key, value)
    match = re.search(r'(?m)^🚀 节点选择\s*=.*$', text)
    if not match:
        raise RuntimeError('缺少主节点策略组')
    line = match.group(0)
    for name in ['🇬🇧 英国节点', '🇰🇷 韩国节点']:
        if name not in line:
            line = line.replace(',🌐 其他节点', f',{name},🌐 其他节点')
    text = text[:match.start()] + line + text[match.end():]
    text = ensure_group_line(text, '🇬🇧 英国节点 =', UK_GROUP, '🇺🇸 美国节点 =')
    text = ensure_group_line(text, '🇰🇷 韩国节点 =', KR_GROUP, '🇬🇧 英国节点 =')
    text = ensure_group_line(text, '🌐 其他节点 =', OTHER_GROUP, '🇰🇷 韩国节点 =')
    text = ensure_group_line(text, '🇺🇸 美国住宅 =', US_RESIDENTIAL_GROUP, '🇺🇸 美国节点 =')
    text = ensure_group_line(text, '🇬🇧 英国住宅 =', UK_RESIDENTIAL_GROUP, '🇬🇧 英国节点 =')
    text = ensure_group_line(text, '🇺🇸 美国普通 =', US_REGULAR_GROUP, '🇺🇸 美国住宅 =')
    text = ensure_group_line(text, '🇬🇧 英国普通 =', UK_REGULAR_GROUP, '🇬🇧 英国住宅 =')
    text = ensure_group_line(text, '📍 WLOC 定位 =', WLOC_GROUP, '🍏 苹果服务 =')
    text = ensure_group_line(text, '💵 美国金融 =', US_FINANCE_GROUP, '📈 券商服务 =')
    text = ensure_group_line(text, '💷 英国金融 =', UK_FINANCE_GROUP, '💵 美国金融 =')
    text = ensure_group_line(text, '🇭🇰 香港家宽 =', HK_RESIDENTIAL_GROUP, '🇭🇰 香港节点 =')
    text = ensure_group_line(text, '🇭🇰 香港普通 =', HK_REGULAR_GROUP, '🇭🇰 香港家宽 =')
    text = ensure_group_line(text, '💳 香港金融 =', HK_FINANCE_GROUP, '📈 券商服务 =')
    text = ensure_group_line(text, '🏠 家宽节点 =', HOME_BROADBAND_GROUP, '🌐 其他节点 =')
    text = ensure_group_line(text, '📚 学术网站 =', ACADEMIC_GROUP, '💷 英国金融 =')
    text = ensure_group_line(text, '🧱 DNS 防泄露 =', DNS_GROUP, '🌐 其他节点 =')
    text = ensure_group_line(text, '🤖 AI 服务 =', AI_GROUP, '🧱 DNS 防泄露 =')
    text = ensure_group_line(text, '🔍 谷歌服务 =', GOOGLE_GROUP, '🤖 AI 服务 =')
    text = re.sub(r'(?m)^🐦 Twitter\s*=.*\n?', '', text, count=1)
    text = ensure_group_line(text, '🌐 社交媒体 =', SOCIAL_MEDIA_GROUP, '🔍 谷歌服务 =')
    text = ensure_group_line(text, '📧 邮件服务 =', MAIL_GROUP, 'Ⓜ️ 微软服务 =')
    text = ensure_group_line(text, 'Ⓜ️ 微软服务 =', MICROSOFT_GROUP, '📧 邮件服务 =')
    text = ensure_group_line(text, '📮 微软邮箱 =', MICROSOFT_MAIL_GROUP, '📧 邮件服务 =')
    # 国内优先模式：未知流量默认直连；严格金融规则在此前已优先匹配并失败关闭。
    text = re.sub(r'(?m)^FINAL,.*$', 'FINAL,DIRECT', text, count=1)
    # FINAL 已直接指定 DIRECT，不再保留容易误选为代理的旧兜底策略组。
    text = re.sub(r'(?m)^🐟 漏网之鱼\s*=.*\n?', '', text, count=1)
    text = normalize_auto_test_groups(text)
    text = re.sub(r'(?m)^RULE-SET,https://raw\.githubusercontent\.com/blackmatrix7/ios_rule_script/master/rule/Shadowrocket/BlockHttpDNS/BlockHttpDNS\.list,.*\n?', '', text)
    text = replace_managed(text, '# CODEX-BEGIN PERSONAL POLICIES', '# CODEX-END PERSONAL POLICIES', PERSONAL_BLOCK, '[Rule]\n')
    # WLOC 脚本与 MITM 域名由 fengsx/wloc 的独立模块维护，避免完整配置更新替换本机 CA 状态。
    text = remove_managed(text, '# CODEX-BEGIN WLOC', '# CODEX-END WLOC')
    text = text.replace('# WLOC HTTPS 解密域名覆盖：Apple 定位、Apple gsp-ssl 与高德定位', '# Google 防跳转所需的 HTTPS 解密域名')
    text = re.sub(r'(?ms)^\[Script\]\n\s*(?=^\[)', '', text, count=1)
    mitm = re.search(r'(?m)^hostname\s*=\s*(.*)$', text)
    if not mitm:
        raise RuntimeError('缺少 MITM hostname')
    hosts = [item.strip() for item in mitm.group(1).split(',') if item.strip() and item.strip() not in WLOC_HOSTS]
    text = text[:mitm.start()] + 'hostname = ' + ', '.join(hosts) + text[mitm.end():]
    mitm_section = re.search(r'(?ms)^\[MITM\]\n(?P<body>.*?)(?=^\[|\Z)', text)
    if not mitm_section:
        raise RuntimeError('缺少 [MITM] 配置段')
    body = re.sub(r'(?m)^enable\s*=.*\n?', '', mitm_section.group('body'), count=1)
    text = text[:mitm_section.start('body')] + body + text[mitm_section.end('body'):]
    CONFIG.write_text(text)
    ensure_gmail_web_rules()

if __name__ == '__main__':
    main()
