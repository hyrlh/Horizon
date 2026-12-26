---
layout: default
title: "Horizon Summary: 2026-12-26 (ZH)"
date: 2026-12-26
lang: zh
---

{% raw %}
> 从 66 条内容中筛选出 10 条重要资讯。

---

**科技博客**
1. [TEPD：多模态大模型的分阶段扩展](#item-tech-blog-1) ⭐️ 9.0/10
2. [Gemini Live 的 WebRTC 架构](#item-tech-blog-2) ⭐️ 8.0/10
3. [Cloudflare 的全局限流](#item-tech-blog-3) ⭐️ 8.0/10
4. [Cloudflare 为 STUN/TURN 构建 UDP 洪泛防护](#item-tech-blog-4) ⭐️ 7.0/10
5. [Autonomous WAF：从请求模式识别协同攻击](#item-tech-blog-5) ⭐️ 6.0/10
6. [AI 攻击下的 Web 防御经验](#item-tech-blog-6) ⭐️ 6.0/10

**财经新闻**
1. [Capital One 拟以约 9.93 亿美元收购 Cars.com](#item-finance-news-1) ⭐️ 7.0/10
2. [Mospec 营收增长但转为毛利亏损](#item-finance-news-2) ⭐️ 6.0/10
3. [旭化成材料 FY2026 年第二季度经营利润增长](#item-finance-news-3) ⭐️ 6.0/10
4. [保险业展望：灾害损失下降，战争风险上升](#item-finance-news-4) ⭐️ 6.0/10

---

## 科技博客

<a id="item-tech-blog-1"></a>
### [TEPD：多模态大模型的分阶段扩展](https://blog.cloudflare.com/tepd-disaggregation/) ⭐️ 9.0/10

rss · Cloudflare Blog · 12月23日 20:11

**「背景」** Cloudflare 认为，传统的 Prefill-Decode（PD）解耦仍未覆盖完整的多模态推理链路：CPU 端的分词会拖慢首 token 延迟，视觉预处理和编码器又会与语言模型争夺 GPU 显存。把这些阶段放在同一 Pod 中，还会造成队列阻塞、编码器显存长期闲置、故障互相影响，以及无法针对不同负载独立扩容。

**「方案」** 作者将分词、视觉编码、Prefill 和 Decode 拆成可独立扩展的 TEPD 服务：分词器运行在 CPU 上，四个单 GPU 编码器支撑生产流量，Rust 负载均衡器负责编排。它复用 vLLM 的渲染流程，并从图片尺寸直接推导视觉 token 网格，因此能在调用编码器前完成精确分词和 KV 缓存命中判断。路由器复现 vLLM 的分页哈希，在本地 GPU/DRAM（L1/L2）和 Mooncake 分布式缓存（L3）中寻找最长缓存前缀，再结合未缓存 token、网络加载、注意力开销和队列估算 Prefill 成本。命中缓存的图片无需再次预处理或编码，新的视觉 embedding 通过 EC Connector 和 Mooncake RDMA 直接传到目标 Prefill GPU；若最终发现缓存已被驱逐，系统会快速失败并重试。基准测试中，TEPD 在 32 路并发下比 PD 获得 4.2 倍请求吞吐，p90 TTFT 从 3.16 秒降至 0.49 秒，并少编码 81% 的图片；缓存路由还把 GPU 命中率从 58.2% 提升到 87.3%。在生产中，p95 TTFT 从 10.31 秒降至 4.96 秒（下降 51.9%），prompt 吞吐提升 24.2%，并跳过了 92.36% 的重复编码。

**「启示」** Cloudflare 的经验表明，多模态推理的瓶颈不只在 Prefill 和 Decode；只有把分词、视觉编码也纳入独立扩缩容，并用精确的 KV 缓存感知路由协调它们，才能同时改善吞吐、尾延迟和资源利用率。代价是需要改造调度器、缓存连接器及故障处理，并处理最终一致缓存带来的重试复杂性。

**标签**: `#multimodal inference`, `#LLM serving`, `#KV cache`, `#vLLM`, `#disaggregated systems`

---

<a id="item-tech-blog-2"></a>
### [Gemini Live 的 WebRTC 架构](https://webrtchacks.com/how-google-uses-webrtc-in-gemini-live/) ⭐️ 8.0/10

rss · WebRTC Hacks · 12月22日 16:20

**「背景」** 早期语音 AI 常用 WebSocket 把音频送入模型，但要实现自然打断、快速响应，并适应抖动和丢包网络，面向实时通信优化多年的 WebRTC 更合适。文章作者指出，Gemini 过去主要通过自定义 UDP 协议或 WebSocket 提供能力，如今 Live Interactions API 已加入原生 WebRTC 支持。

**「方案」** Gemini 采用客户端发起 Offer 的单一双向 PeerConnection，将音频、视频和数据通道捆绑在同一连接中；服务端通过 API 创建会话并签发临时令牌，浏览器再直接向 Google 完成信令。连接不配置 STUN/TURN，而使用 ICE-Lite 和公开地址，并提供 UDP 3478、TCP 19305 及 SSL-TCP 443，同时协商 IPv4 与 IPv6，以兼顾低延迟和防火墙穿透。媒体侧以 Opus 音频和 VP8 视频为主，协商了 RED、拥塞控制等扩展，但没有 NACK 重传；视频文档建议约 1 fps，也可以把 JPEG 帧放进数据通道。名为“events”的 DataChannel 传输 JSON 事件，包括转写、文本输入、函数调用和交互状态，音频则由浏览器通过 RTP 处理，因此不必像 WebSocket 接口那样传输 PCM 音频块。作者将这些选择与 OpenAI 的实现比较后认为，Gemini 混合了类似 Google Meet 的 ICE-Lite 和端口策略，以及偏 Chrome 的编解码配置，但目前只能输入音频、视频和文本，输出仍限于音频与文本，尚无视频输出、SIP 或更适合联络中心的控制接口。

**「启示」** 文章的核心判断是，随着语音代理走向低延迟、多模态交互，WebRTC 正从人与人通信基础设施扩展为主流 Voice AI 的实时传输层。Gemini 的实现也显示，短期重点会是继续优化 WebRTC 的延迟、拥塞和媒体处理，而更简单的 WebTransport 是否会在更长时间尺度上替代它，仍未确定。

**标签**: `#WebRTC`, `#RTP and codecs`, `#Voice AI`, `#ICE and connectivity`, `#Real-time media`

---

<a id="item-tech-blog-3"></a>
### [Cloudflare 的全局限流](https://blog.cloudflare.com/global-rate-limiting/) ⭐️ 8.0/10

rss · Cloudflare Blog · 12月21日 14:00

**「背景」** Cloudflare 既有的 Web 应用防火墙限流按数据中心分别计数：基于 IP 的请求通常固定到同一地点，但 API 密钥、会话 ID 或路径等特征可能分散到全球多个数据中心，导致各地都未超阈值、总流量却已压垮源站。客户因此只能猜测每个数据中心应采用的额度，难以把限制准确绑定到源站容量。

**「方案」** 新方案把匹配规则的请求先在入口处本地计数，再通过异步后台同步增量，让所有地点依据持续更新的全局计数执行同一个阈值；无需跨区域同步等待，因此保持边缘低延迟，但尖峰期间可能因传播窗口暂时放行额外请求。为避免全量复制数十亿计数器，Cloudflare 的观测显示约 99% 的计数器在观察窗口内只出现在一个数据中心，于是系统用全局服务收集计数器键的哈希指纹，发现同一指纹来自第二个地点时才“升级”该计数器。升级后的计数器通过代理、数据中心、区域组成的分层推送架构传播，并用聚合、订阅、背压和内存缓存控制带宽、负载与内存；哈希碰撞只会造成少量额外复制。若全局同步延迟或不可用，各数据中心仍按本地计数立即限流，因此不会弱于原有保护，但作者尚未给出传播延迟、超发量或生产故障率等量化结果。该功能目前处于 Advanced Rate Limiting 早期访问阶段，IP 限流不使用全局计数，后续仍需解决高基数键、缩短传播窗口及跨 340 多个异构数据中心的可靠性问题。

**「启示」** 作者的核心判断是：全球限流不必把每个计数器同步到每个地点，而应先识别真正跨地域的稀疏子集，再以异步分层复制换取可接受的全局性、边缘延迟与故障韧性之间的平衡。

**标签**: `#distributed systems`, `#rate limiting`, `#edge computing`, `#replication`, `#traffic management`

---

<a id="item-tech-blog-4"></a>
### [Cloudflare 为 STUN/TURN 构建 UDP 洪泛防护](https://blog.cloudflare.com/dos-protection-stun-turn/) ⭐️ 7.0/10

rss · Cloudflare Blog · 12月22日 18:28

**「背景」** Cloudflare Realtime 通过 STUN 帮助端点发现公网地址，并用需要认证的 TURN 在直连失败时中继媒体；这类服务依赖高吞吐、低延迟的 UDP，因此也容易成为洪泛攻击目标。此前边缘 DoS 防护按所有来源共享 UDP 包速率上限，2025 年一次流量突增触发该上限，导致正常 TURN 通信也丢包，暴露出“保护服务却影响用户”的问题。

**「方案」** Cloudflare 先在协议层过滤噪声：检查数据包是否符合 STUN/TURN 格式，并为每个终端用户设置速率限制，从而让无效流量尽早被丢弃。虽然 XDP 性能最佳，但它位于 Linux 路由之前，会让网卡上的每个数据包都经过处理并进入所有边缘流量的关键路径；因此团队选择路由到目标套接字后、进入用户态前触发的 socket-filter eBPF。STUN 是无状态协议，可直接按 RFC 8489 校验；TURN 则需要确认数据包对应仍存在的 allocation（租用的中继地址和端口），于是用户态 TURN 服务在 allocation 创建、更新或删除时，把状态同步到 eBPF map，过滤器据此查表放行或丢弃媒体包。上线后，2026 年 11 月一次持续 72 小时的异常期间，公共 STUN 服务仍收到大量无效包，但观测到的 UDP 洪泛峰值不再接近 2025 年事件；作者据此认为新过滤器减轻了 STUN/TURN 出口路径的压力，不过文章未给出延迟、丢包率、资源开销或误判率的量化数据。

**「启示」** 文章的核心结论是，实时 UDP 服务不能只依赖所有来源共享的粗粒度限流，而应在不触碰全局关键路径的前提下，把协议校验、按用户限流和有状态连接信息结合到套接字级 eBPF 过滤中。这个设计以少量状态同步换取更早的无效流量丢弃，为其他低延迟 STUN/TURN 或实时 UDP 服务提供了可迁移的防护思路。

**标签**: `#WebRTC/STUN/TURN`, `#UDP DoS protection`, `#eBPF/XDP`, `#Linux networking`, `#real-time media`

---

<a id="item-tech-blog-5"></a>
### [Autonomous WAF：从请求模式识别协同攻击](https://blog.cloudflare.com/autonomous-waf/) ⭐️ 6.0/10

rss · Cloudflare Blog · 12月22日 20:50

**「背景」** 传统 WAF 擅长逐请求识别 SQL 注入、路径遍历等已知攻击特征，却难以发现每个请求都看似正常、但组合起来构成扫描或攻击的行为。Cloudflare 观察到，像 ARTEX 这样的攻击框架会轮换工具、IP 和 TLS 指纹，持续探测备份文件、管理接口并尝试登录，因此真正的信号存在于客户端或客户端群体跨请求、跨时间的行为序列中。

**「方案」** Autonomous WAF 面向已加入的站点大约每 10 分钟分析近期流量，并与该站点自身的历史基线比较：启发式统计先找出异常流量窗口，轻量 ML 模型过滤可能只是营销活动、部署变更或节日流量的正常变化，再由多个 LLM 复核高分案例并生成解释和建议规则。系统只处理压缩后的流量摘要与元数据，推理运行在 Cloudflare 基础设施上；规则会依据 JA4、ASN、用户代理、方法和路径等难以同时伪造的属性构建，并先回放最近 7 天流量，以尽量避免误伤。当前闭测版只告警、不自动拦截，且在无法安全生成规则时宁可不推荐；首 65 小时内 17 个站点产生 15 组检测，发现了扫描、探测和滥用等逐请求防御漏过的活动，但只有 13 组带有挑战规则建议。作者报告称，内部标注基准中高危和严重告警约 96% 为真实攻击、覆盖约一半攻击，另有 180 多个安静流量窗口未触发误报，不过样本很小、持续活动占据多数告警，尚不足以给出真实环境准确率。未来计划是在客户选择后自动部署并撤销临时规则，在攻击者更换工具或 IP 时持续更新防护；这些自动阻断能力及更短分析周期仍待 beta 验证。

**「启示」** 作者的核心判断是，面对会变换身份和策略的自动化攻击，WAF 需要从“这个请求是否恶意”扩展到“这组请求是否共同构成异常行为”。该方案展示了基线检测、模型复核和历史回放结合的可行方向，但其防护效果与自动化闭环仍依赖更大规模、长期的真实流量验证。

**标签**: `#Web application firewalls`, `#Stateful attack detection`, `#Anomaly detection`, `#LLM-assisted security`, `#Bot and vulnerability scanning`

---

<a id="item-tech-blog-6"></a>
### [AI 攻击下的 Web 防御经验](https://blog.cloudflare.com/defending-against-ai-powered-cyber-attacks/) ⭐️ 6.0/10

rss · Cloudflare Blog · 12月22日 17:10

**「背景」** Cloudflare 称，攻击者正借助代理式攻击框架，把原本需要人工试错的侦察、凭据利用和数据窃取自动化，防守薄弱点也从传统生产站点扩展到测试、开发、预览和遗留系统。这些非生产环境往往含有生产代码、凭据或克隆数据，却缺少同等的监控与访问控制；不过，文中的事件和数据主要来自 Cloudflare 自身团队，缺乏独立佐证。

**「方案」** 文章以一宗匿名事件说明攻击链：攻击者先枚举公开的 Pull Request 预览地址，随后利用未受保护的平台别名、可预测的会话编号和未撤销的有效令牌，绕过边界并持续抓取数据；另一个案例则把 CSRF 令牌、半完成登录、顺序发票编号和对象级授权缺陷串联起来，在 24 小时内读取了 7156 份文档。Cloudflare 还观察到代理会根据重定向、状态码和错误信息即时改换路径、伪装浏览器或修正请求体，因此防御重点应从单一签名转向身份、状态和业务逻辑。建议全面盘点域名、子域名、API 及影子 IT，为内部、管理和非生产应用部署身份门控并消除源站绕过，确保 WAF 处于主动拦截而非仅记录模式；同时修复授权、令牌校验、MFA 和输入验证问题。对于 API，应按令牌、API 密钥或会话而非仅按 IP 限速，对导出和分页接口设置短时突发与长时累计阈值，并在反复触发时自动告警、撤销令牌；文中还推广其自适应 WAF、漏洞发现和安全审计产品，但未充分讨论误报及跨平台实施成本。

**「启示」** 作者的核心判断是：AI 并未创造所有新漏洞，却显著缩短了从暴露面发现到业务逻辑利用的时间，因此防守必须优先减少可达性、强化身份边界，并延长攻击者完成目标所需的时间。真正可迁移的经验，是把非生产资产、令牌生命周期和业务流程中的组合缺陷纳入同一套持续防御，而不是只依赖传统 WAF 规则。

**标签**: `#agentic cybersecurity`, `#web application security`, `#API and token security`, `#rate limiting`, `#business logic vulnerabilities`

---

## 财经新闻

<a id="item-finance-news-1"></a>
### [Capital One 拟以约 9.93 亿美元收购 Cars.com](https://www.cnbc.com/2026/12/21/capital-one-cars-dot-com-acquisition.html) ⭐️ 7.0/10

Capital One 已同意以全现金方式收购 Cars.com，报价为每股 17 美元、交易总额约 9.93 亿美元，预计于 2027 年第一季度完成。

rss · CNBC Finance · 12月21日 21:05

**「背景」** Cars.com 每月服务超过 2,400 万名汽车买卖用户，并与近 2 万家经销商合作；Capital One 希望将其与 Auto Navigator 购车及贷款平台、Dealer Navigator 经销商融资工具结合。

**标签**: `#M&A`, `#Capital One`, `#Cars.com`, `#Auto Finance`, `#Digital Marketplaces`

---

<a id="item-finance-news-2"></a>
### [Mospec 营收增长但转为毛利亏损](https://news.google.com/rss/articles/CBMiYkFVX3lxTE5fb2dLajVjQmpNUEg0a3h1SXJHanlrR1k1VFF2aktZYUZKZUJ3SVJnbnRGM19mczE4UHVpYzdJRVZuSmRyMnpCTUlsUzJzd0VIS1B6MmhTWmZJZGI3cFg5UlVB?oc=5) ⭐️ 6.0/10

台湾 Mospec Semiconductor 称，2026 财年前三季度营收同比增长 17.5%，但转为毛利亏损；每股收益为亏损新台币 1.32 元，而上年同期为盈利。

rss · Google News Investment Research · 12月23日 10:54

**「背景」** 每股收益（EPS）是公司利润分摊到每股股票后的金额；本次数据表明，营收增加并未转化为盈利。

**标签**: `#Semiconductors`, `#Company earnings`, `#Taiwan equities`, `#Profitability`, `#Revenue growth`

---

<a id="item-finance-news-3"></a>
### [旭化成材料 FY2026 年第二季度经营利润增长](https://news.google.com/rss/articles/CBMiYEFVX3lxTE1rdDNPN2xkMWdhTFRrVEx5Q3NvTlVBa0lRbnNsN0VuV0xiSUNrbkZSSU8wdzlReDlnZldURVdzVVlsaklJZE1obVA2ckFiT1F3dTVqWGF0Z1JkXzNPNnZGcg?oc=5) ⭐️ 6.0/10

据报道，旭化成材料 FY2026 年第二季度经营利润同比增长 28.6%至 56 亿日元，公司将全年股息上调 60 日元至 180 日元；报道将利润增长归因于美国半导体需求。

rss · Google News Investment Research · 12月22日 14:54

**「背景」** 目前提供的内容仅为标题，未披露上年同期经营利润、公司业绩指引或更详细的需求数据。

**标签**: `#Asahi Yukizai`, `#Earnings`, `#Semiconductors`, `#Dividends`

---

<a id="item-finance-news-4"></a>
### [保险业展望：灾害损失下降，战争风险上升](https://www.cnbc.com/2026/12/22/insurers-outlook-hurricanes-war-el-nino.html) ⭐️ 6.0/10

保险公司在 2026 年维持盈利，全球自然灾害承保损失预计为 900 亿美元，低于 2025 年的 1120 亿美元；业内人士预计，竞争和充足的承保能力将继续令亚洲商业保险价格在 2027 年承压。

rss · CNBC Finance · 12月22日 05:53

**「背景」** 战争风险保费显著上升，部分霍尔木兹海峡高风险船舶的报价在 2026 年达到船舶价值的 7.5%至 12.5%，而冲突升级前通常约为 0.15%至 0.25%；与此同时，2026 年前九个月亚太地区约 310 亿美元的自然灾害经济损失中仅有 30 亿美元投保。

**「影响」** 亚洲企业可能在 2027 年获得更具竞争力的保险条款，但未投保的灾害损失仍将主要由企业、政府和社区承担。

**标签**: `#Insurance`, `#Natural Disasters`, `#War Risk`, `#Asia-Pacific Markets`, `#Climate Risk`

---
{% endraw %}
