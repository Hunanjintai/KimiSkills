# 页面事实与 SEO／GEO 标准

## 事实记录

每个候选至少记录：

- `candidate_id`、OEM、参考品牌、零件名称、已核验机型及有证据的机型类别。
- 序列号范围、安装位置、材料、ID／OD／长度；无证据则空字符串。
- 每个来源的名称、标题、URL、实际访问日期和具体支持字段。
- 相关零件的 OEM、关系类型、已核验 URL；没有则为空列表。
- 图片原始来源 URL、采集日期、处理版本和页面使用位置。
- 页面真实最近复核日期。
- 供应路线：`original_partner`（该件号已确认合作伙伴原厂货源）、`jintai_aftermarket`、`custom` 或 `unconfirmed`。原厂路线另记实际品牌、货源凭证、货期和报价有效期；未提供时不得升级成明确原厂供货承诺。

允许的来源证明键：`oem`、`part`、`brand`、`models`、`part_type`。每个来源只证明其实际观察到的字段，不能由一个来源外推全部事实。

## 七项内容模块

1. **直接回答**：OEM＋零件名＋参考品牌＋主要适配机型；首屏补充双供应路线：选定 OEM 可经供应合作伙伴询购原厂件，同时提供锦泰制造的售后或定制替代件。具体路线、品牌与可供情况按件号及报价确认。
2. **适配表**：机型、序列号范围、安装位置；无证据字段留空并解释空白含义。
3. **产品与材料**：OEM、参考品牌、零件名和类型；材料与尺寸没有证据就留空。
4. **自有证据预留**：只有真实存在的实拍、图纸、检验或样品核对才能展示，不虚构。
5. **外部来源**：逐项说明证明什么、不证明什么，附真实访问日期。
6. **采购前核对**：OEM、品牌机型与序列号、ID／OD／长度、材料／油槽／法兰、润滑要求、旧件及安装位置照片。
7. **相关已核验零件**：同机型、同铰点或同维修套件；没有就显示空状态。

底部 12 个产品分类只是功能导航，不是适配证据或页面独特价值。

## 英文首句示例

> AT203998 is a John Deere OEM reference for a Bushing - Bellcrank Link referenced for the 344G Wheel Loader.

紧接显示：

> Hunan Jintai offers two supply routes: genuine/original parts sourced through supply partners for selected OEM references, and Jintai-manufactured aftermarket or custom replacement parts. Confirm the supply route, brand and availability for this OEM before ordering.

只有在证据支持时才替换 OEM、零件、品牌、机型或机型类别。其他语种由翻译 AI 员工基于锁定母版生成。只有该 OEM 已核实原厂货源时，才可把通用“选定 OEM 可能可供”升级为明确路线，并同时记录实际品牌、货源和报价边界。

## SEO／GEO 基线

- title 与 H1 将 OEM 前置，包含有证据的机型和机型类别；meta description、Open Graph、Twitter、正文和 JSON-LD 的供应口径必须一致。
- 唯一 canonical；六语互链 hreflang，另有 `x-default` 指向英文规范页。
- 图片 ALT 使用具体 OEM、零件、品牌和机型，供应路线未确认时用中性的 `OEM supply options`，不堆关键词，也不把第三方图片称为原厂实物图。
- 稳定锚点：`fitment`、`specifications`、`pre-order-checks`、`sources`、`related-parts`、`product-range`。
- Open Graph 至少包含 `og:type`、`og:title`、`og:description`、`og:url`、`og:image`、`og:image:alt`；社交分享图使用兼容的 JPEG 绝对 URL。
- JSON-LD 使用一个 `@graph`：WebPage `mainEntity` 指向 Product，`breadcrumb` 指向 BreadcrumbList；Product `mainEntityOfPage` 回指 WebPage。
- WebPage 的 `dateModified` 等于真实最近复核日期，来源可列为 `citation`；锦泰制造件的 Product 品牌为 Hunan Jintai，参考整机品牌放在 `additionalProperty`。明确销售原厂件时，Product 品牌必须按逐件证据填写，不能继续默认 Hunan Jintai。
- BreadcrumbList 与可见面包屑一致，品牌项链接真实品牌页。

## 图片标准

- 1200×1200 JPEG 白底，最长边按画布 80% 放置，不等同于产品像素面积占 80%。
- 浅绿色、30° 斜向 `hunanjintai.com` 平铺水印，避免过深、过密。
- 使用确定性裁剪、Lanczos 缩放和温和清晰度／对比度处理；不把优化放大称为高清重绘。
- 第三方图片按确认规则处理后可上架，但必须可追溯，不能冒充自有实拍或原厂授权图。
- 600／1200 WebP、AVIF 配 `srcset`／`sizes`，JPEG 回退；主图高优先级、不懒加载，下方非关键图片才考虑懒加载。

## 不做事项

- 不写“全系列通用”、候选材料、候选尺寸或图片推测的安装位置。
- 不添加无法证明的报价、库存、评分、认证、MOQ、交期、竞品对比或原厂关系。
- 不为 GEO 给全站套相同 FAQ 或 FAQPage，不购买群发外链，不在社区批量灌水。
- 不为单个零件创建空薄机型聚合页；积累多个真实相关零件后再评估。
