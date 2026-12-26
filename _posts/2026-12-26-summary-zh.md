---
layout: default
title: "Horizon Summary: 2026-12-26 (ZH)"
date: 2026-12-26
lang: zh
---

{% raw %}
> 从 22 条内容中筛选出 8 条重要资讯。

---

**科技博客**
1. [TEPD：多模态大模型推理的分阶段扩展](#item-tech-blog-1) ⭐️ 9.0/10
2. [Cloudflare 的全球限流系统](#item-tech-blog-2) ⭐️ 8.0/10
3. [Gemini Live 为何采用 WebRTC](#item-tech-blog-3) ⭐️ 7.0/10
4. [Cloudflare Realtime 的 UDP 洪泛防护](#item-tech-blog-4) ⭐️ 7.0/10
5. [Cloudflare 推出自治 WAF](#item-tech-blog-5) ⭐️ 6.0/10
6. [AI 攻击前线：守住非生产环境与身份边界](#item-tech-blog-6) ⭐️ 6.0/10

**财经新闻**
1. [保险业展望：2027 年灾害与战争风险并存](#item-finance-news-1) ⭐️ 6.0/10
2. [Capital One 将以约 9.93 亿美元收购 Cars.com](#item-finance-news-2) ⭐️ 6.0/10

---

## 科技博客

<a id="item-tech-blog-1"></a>
### [TEPD：多模态大模型推理的分阶段扩展](https://blog.cloudflare.com/tepd-disaggregation/) ⭐️ 9.0/10

rss · Cloudflare Blog · 12月23日 20:11

**「背景」** Cloudflare 认为，仅拆分计算密集的 prefill（处理完整输入）与内存密集的 decode（逐 token 生成），还不足以高效服务多模态模型，因为 CPU tokenization 会阻塞请求，视觉编码又会占用本可用于 KV cache 的 GPU 显存。尤其是包含多张大图的请求，单体部署还会放大排队、故障隔离和按需扩缩容问题。

**「方案」** 他们将架构扩展为 TEPD，把 tokenization、vision encoding、prefill 和 decode 分成可独立扩展的服务：tokenizer 使用 CPU，视觉编码器运行在专用 GPU，Rust 负载均衡器负责编排，并通过 vLLM 的渲染流程保持一致的模板和分词结果。负载均衡器可直接从图像尺寸推算视觉 token 网格，在调用编码器前得到完整 token 序列并查询 KV cache；它复现 vLLM 的分页哈希，在本地 GPU/DRAM（L1/L2）和 Mooncake 分布式缓存（L3）之间选择缓存前缀最长、预计 TTFT 最低的 prefill 节点。若图像已被缓存前缀覆盖，就跳过图像预处理和视觉编码；未缓存的图像则并行编码，并通过 Mooncake RDMA 直接传入目标 prefill GPU，同时允许 prefill 先加载 KV 页面，缓存判断失准时再快速失败重试。为此他们还实现了维护缓存页索引的 KV Lookup，并修复了 Mooncake 读取调度延迟和视觉 embedding 缓冲区泄漏等问题。以 DeepSeek-V4.1-Flash-1214 为例，受控测试中 TEPD 的 p90 TTFT 从 3.16 秒降至 0.49 秒、32 并发吞吐提升至基线的 4.2 倍，并将编码图像数减少 81%；生产中 p95 TTFT 从 10.31 秒降至 4.96 秒，prompt 吞吐提高 24.2%，92.36% 的编码调用被跳过。

**「启示」** 作者的核心结论是，多模态推理的可扩展性不应止于 prefill/decode 拆分；把 tokenization 和视觉编码也独立出来，并用精确的 KV-cache 感知路由连接各阶段，能同时改善尾延迟、吞吐和 GPU 资源利用率。代价是需要跨服务传输、最终一致的缓存索引以及对推理引擎的定制和修补，因此这更像一套面向生产系统的工程架构，而非单一模型优化。

**标签**: `#multimodal inference`, `#KV-cache routing`, `#vLLM`, `#GPU serving`, `#latency and throughput`

---

<a id="item-tech-blog-2"></a>
### [Cloudflare 的全球限流系统](https://blog.cloudflare.com/global-rate-limiting/) ⭐️ 8.0/10

rss · Cloudflare Blog · 12月21日 14:00

**「背景」** Cloudflare 原有的 Web 应用防火墙限流只在单个数据中心统计。对 IP 地址尚可，因为请求通常固定到同一地点；但 API 密钥、会话 ID 或路径等特征可能跨越全球多个数据中心，导致每处都未超阈值、总流量却已超过源站承载能力，客户只能反复猜测各地应配置的限额。

**「方案」** 新系统让请求先在入口数据中心本地计数，再通过异步、分层复制把各地增量汇总成全球计数；各地用最近一次同步的总量立即执行，避免为每个请求增加跨地域往返延迟。异步意味着突发流量期间计数会短暂落后，因此系统同时保留本地阈值检查：若某地先超限就立即阻断，全球同步不可用时也退回原有的单数据中心保护。Cloudflare 通过采样发现约 99% 的计数器在观测窗口内只出现在一个数据中心，于是不再预测哪些键会全球化，而是用全局服务收集计数器键的哈希指纹；同一指纹出现在第二个地点时，才将其“升级”为需要复制的计数器。复制采用代理内存中的底层、数据中心中层和区域顶层推送架构，借助聚合、订阅、背压、缓存与过期策略控制带宽、内存和异构边缘设备的负载。该功能仍处于 Advanced Rate Limiting 早期访问阶段，后续还需降低传播窗口、处理 API 密钥和会话 ID 这类高基数特征，并验证跨 340 多个数据中心的可靠性。

**「启示」** 作者的核心判断是，全球限流不必追求强一致或复制所有计数器：以本地快速执行和故障回退兜底，再异步发现并同步少数真正跨地域的计数器，就能在可接受的传播窗口内扩大保护范围。这个取舍把全球一致性成本限制在必要对象上，同时保留了边缘系统最看重的低延迟与韧性。

**标签**: `#distributed systems`, `#rate limiting`, `#edge infrastructure`, `#eventual consistency`, `#DDoS protection`

---

<a id="item-tech-blog-3"></a>
### [Gemini Live 为何采用 WebRTC](https://webrtchacks.com/how-google-uses-webrtc-in-gemini-live/) ⭐️ 7.0/10

rss · WebRTC Hacks · 12月22日 16:20

**「背景」** 早期语音 AI 通常用 WebSocket 把音频送入模型，但要实现自然对话，还必须处理低延迟、打断和不稳定网络。作者认为，WebRTC 多年积累的抖动缓冲、拥塞控制和丢包恢复机制，正使它从人与人通信的基础设施转向实时语音与多模态 AI 的合适选择。

**「方案」** Google 此前的 Gemini API 主要依赖 WebSocket，如今 Live Interactions API 增加了原生 WebRTC，浏览器通过服务端创建交互并获取的临时令牌，直接向 Google 发送 Offer。作者根据一次连接追踪和文档分析发现，Gemini 使用一条承载音频、视频和数据通道的双向 PeerConnection；ICE 采用 Lite 模式，不配置 STUN/TURN，而是结合 UDP 3478、TCP 19305 和 443 上的 SSL-TCP 候选地址，并同时协商 IPv4 与 IPv6。音频以 Opus 传输并协商 RED，视频主要是 VP8，也可通过 DataChannel 发送约 1 帧/秒的视频或 JPEG；音频和视频则由 RTP 承担，名为“events”的 DataChannel 传递转写、文本、状态事件以及函数调用。与 OpenAI 相比，Gemini 目前只支持音频和文本输出，尚无 WebRTC 视频输出、SIP 或 Webhook 等面向呼叫中心的接口；作者还从 Meet 式 ICE 特征与 Chrome 式编解码配置推测其可能复用了部分 Google 基础设施，但这一点并未被直接证实。

**「启示」** 作者的核心判断是，WebRTC 正在成为实时语音 AI 的主流传输层，因为它更适合低延迟、可打断且网络条件多变的交互。Gemini 的实现仍有产品和集成缺口，未来也可能受到 WebTransport 等协议挑战，但短期重点仍是围绕 AI 特性继续优化 WebRTC。

**标签**: `#WebRTC`, `#Gemini Live`, `#RTP and codecs`, `#ICE and SDP`, `#Voice AI`

---

<a id="item-tech-blog-4"></a>
### [Cloudflare Realtime 的 UDP 洪泛防护](https://blog.cloudflare.com/dos-protection-stun-turn/) ⭐️ 7.0/10

rss · Cloudflare Blog · 12月22日 18:28

**「背景」** Cloudflare Realtime 为 STUN 和 TURN 提供全球化的低延迟服务：STUN 帮助客户端发现公网地址，TURN 则在直连失败时中继媒体流量。由于这些服务主要使用 UDP、公开可达且吞吐量高，传统按服务共享的速率限制在 2025 年一次洪泛中误伤了正常用户，攻击流量触发阈值后导致合法 TURN 通信丢包。

**「方案」** Cloudflare 的改进思路是先识别协议噪声，再把限制细化到用户：过滤器检查数据包是否符合 STUN/TURN 结构，并对每个终端用户实施速率限制，从而丢弃随机 UDP 流量，减少攻击流量到达会触发共享出口保护的程度。虽然 XDP 在 eBPF 过滤方式中性能最好，但它位于 Linux 路由之前，会把处理成本放到所有进入边缘网络的数据包的关键路径上，因此团队选择了路由完成后、数据包进入用户态前触发的 socket-level BPF hook。STUN 是无状态协议，只需依据 RFC 8489 校验格式；TURN 则要验证数据包对应的租约 allocation 是否存在，用户态 TURN 服务在 allocation 创建、更新和删除时把状态同步到 eBPF map，过滤器据此丢弃无效目标的数据包。文章称，2026 年 11 月 18—21 日 STUN 收到异常的大量无效包时，仍出现 UDP 峰值，但没有重现 2025 年事件的规模，作者据此认为该方案缓解了 STUN/TURN 出口路径的压力；不过文章没有给出量化的性能或降损基准。

**「启示」** 作者的核心结论是，实时 UDP 服务不能只依赖面向整个服务的共享阈值，而应结合协议感知验证、按用户限流和尽可能靠近 socket 的内核过滤。这个案例也表明，eBPF 的最佳落点未必是最快的 XDP，而是要在过滤收益与不影响全局网络关键路径之间取舍。

**标签**: `#WebRTC/STUN/TURN`, `#UDP DoS protection`, `#eBPF/XDP`, `#network performance`

---

<a id="item-tech-blog-5"></a>
### [Cloudflare 推出自治 WAF](https://blog.cloudflare.com/autonomous-waf/) ⭐️ 6.0/10

rss · Cloudflare Blog · 12月22日 20:50

**「背景」** 传统 WAF 擅长在单个请求中识别 SQL 注入、路径遍历等已知攻击特征，却难以发现由多个看似正常请求组成的协同攻击。文章以 ARTEX 等代理式攻击框架为例：攻击者会跨请求探测敏感路径、尝试登录，并轮换 IP 和 TLS 指纹，使真正的威胁隐藏在一段时间内的行为模式中。

**「方案」** Cloudflare 推出处于企业客户封闭测试阶段的 Autonomous WAF，约每 10 分钟把一个站点近期流量与自身历史基线比较，寻找异常流量占比、错误率、端点突发和扫描序列。启发式检测先筛选候选，轻量模型排序并排除营销活动或大型促销等正常变化，随后由多个 LLM 复核、解释攻击并生成自定义规则；系统只处理压缩后的流量摘要和元数据，规则还会在过去 7 天流量上回放，以降低误伤。当前功能只告警和推荐规则，不会自动拦截，用户仍需人工审核；未来计划在用户选择后部署可过期的临时规则，并持续应对攻击者更换工具或网络位置。厂商称，内部标注基准中高、严重告警约 96%对应真实攻击，但只覆盖约一半攻击；封闭测试前 65 小时在 17 个区域发现 15 起检测，且样本少、活动分布偏斜，因此尚不能代表线上准确率。

**「启示」** 作者的核心判断是，面对状态化、跨客户端且不断变化的攻击，WAF 需要从逐请求签名扩展到基于站点基线的时间序列检测。Autonomous WAF 展示了告警、规则验证与未来自动缓解的方向，但其实际价值仍取决于更大规模测试能否证明检测稳定且不会伤害正常流量。

**标签**: `#Web Application Firewalls`, `#Anomaly Detection`, `#Bot and Abuse Detection`, `#Threat Intelligence`, `#Security Operations`

---

<a id="item-tech-blog-6"></a>
### [AI 攻击前线：守住非生产环境与身份边界](https://blog.cloudflare.com/defending-against-ai-powered-cyber-attacks/) ⭐️ 6.0/10

rss · Cloudflare Blog · 12月22日 17:10

**「背景」** Cloudflare 作者认为，具备自主迭代能力的攻击框架正在改变 Web 攻击节奏：攻击者会利用错误信息调整路径、伪装和请求载荷，并把重点从 SQL 注入转向业务逻辑、令牌校验和授权缺陷。文章同时是厂商基于其事件响应团队观察的自述，称事件响应呼叫量大幅上升，但证据主要来自 Cloudflare 客户环境，结论应结合这一立场理解。

**「方案」** 一个匿名案例显示，生产边界最初抵挡了常见探测，但公开的拉取请求预览暴露了 4200 多份测试报告；随后未受保护的平台默认域名绕过了自定义域名的防护，泄露约 200 个会话和 100MB 数据，攻击者还用有效令牌在账户内活动了 10 小时。另一起攻击中，代理通过错误响应逐步修正请求，并用 35 个 Tor 出口 IP 轮换；在 CSRF、半认证状态和顺序发票 ID 的组合下，24 小时取走了 7156 份文档。作者建议先盘点所有域名、子域名、API 和遗留系统，给测试、预览及内部应用施加与生产同级的访问控制，消除未保护的平台别名，并用身份网关、受限源站连接和 JWT 校验阻断绕过。对数据读取和导出接口，应按令牌、API 密钥或会话而非仅按 IP 限流，例如每个 Bearer 令牌每分钟 60 次、超限封禁 10 分钟，再用真实流量调阈值、叠加长窗口限制并触发令牌撤销；文章还推广了 Cloudflare 的自适应 WAF、漏洞发现和安全审计产品。

**「启示」** 文章的核心判断是，面对能快速试错和分散来源的 AI 攻击，防守重点不只是识别单次恶意请求，而是缩小暴露面、在身份边界验证授权，并用与会话绑定的控制拖慢持续取数，从而为检测和响应争取时间。

**标签**: `#web application security`, `#agentic attacks`, `#API security`, `#rate limiting`, `#incident response`

---

## 财经新闻

<a id="item-finance-news-1"></a>
### [保险业展望：2027 年灾害与战争风险并存](https://www.cnbc.com/2026/12/22/insurers-outlook-hurricanes-war-el-nino.html) ⭐️ 6.0/10

2026 年非寿险公司在全球自然灾害保险损失从 2025 年的 1120 亿美元降至 900 亿美元的背景下保持盈利；受访专家预计，充足承保能力和激烈竞争将使亚洲多数地区的商业保险价格在 2027 年保持对买方有利，但大型台风或洪水可能改变这一判断。

rss · CNBC Finance · 12月22日 05:53

**「背景」** Aon 估计，2026 年前九个月全球自然灾害造成的经济损失为 2040 亿美元，其中 55%没有保险覆盖；亚太地区损失约 310 亿美元，但仅约 30 亿美元投保。

**「影响」** 亚太地区约 90%的灾害损失未投保，意味着企业、政府和社区仍需承担大部分灾后财务成本，而保险价格走低可能为企业扩大保障提供机会。

**标签**: `#Insurance`, `#Catastrophe Risk`, `#War Risk`, `#Climate and Weather`, `#Asia-Pacific`

---

<a id="item-finance-news-2"></a>
### [Capital One 将以约 9.93 亿美元收购 Cars.com](https://www.cnbc.com/2026/12/21/capital-one-cars-dot-com-acquisition.html) ⭐️ 6.0/10

Capital One 已同意以全现金方式收购 Cars.com，报价为每股 17 美元、交易总额约 9.93 亿美元；交易预计于 2027 年第一季度完成。

rss · CNBC Finance · 12月21日 21:05

**「背景」** 这笔交易将把 Cars.com 的汽车买卖平台并入 Capital One Auto，后者还运营帮助消费者估算车贷的 Auto Navigator 和服务经销商融资的 Dealer Navigator；Cars.com 首席执行官 Tobi Hartmann 预计继续留任。

**标签**: `#Mergers and acquisitions`, `#Capital One`, `#Cars.com`, `#Auto finance`, `#Digital marketplaces`

---
{% endraw %}
