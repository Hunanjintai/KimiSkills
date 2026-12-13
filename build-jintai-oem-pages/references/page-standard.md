# OEM V3 页面事实与 SEO／GEO 标准

## 内部事实记录

每个候选至少记录：

- `candidate_id`、规范 OEM 大小写、公共 URL slug、参考品牌、零件名称、已核验机型和安装位置。
- 可选交叉号及真实类型；只有该 OEM 有资料时填写，不跨候选复制。
- 材料、ID／OD／长度等未确认事实；公开 V3 不展示外部目录参考尺寸。
- 每个来源的名称、标题、URL、实际访问日期和具体支持字段，仅保存在内部档案。
- 相关零件的 OEM、关系类型和已核验 URL；没有则为空列表。
- 图片原始来源 URL、采集日期、处理版本和页面使用位置。
- 页面真实修改／复核日期。
- 供货口径：锦泰可制造该 OEM 的中国制造替代件；材料、尺寸和技术要求按客户要求确认；报价依据确认规格和数量。原厂件为联系咨询路线，实际品牌、来源和可供情况逐件确认。

## V3 公开模块

1. **直接回答与询价问题**：OEM＋零件名＋参考品牌＋主要适配机型，保留品牌和行业真实内链。
2. **中国制造与报价说明**：说明替代件由锦泰在中国制造，材料和尺寸按要求确认，报价依据确认规格和数量。
3. **固定咨询句**：`Please contact us for more information on original parts or replacement parts with equivalent material specifications.`
4. **Supply route and country of origin**：原厂件咨询、中国制造替代件、替代件原产国、稳定报价依据四行。
5. **适配表**：只显示机型和安装位置；无证据字段留空，不显示序列号空列。
6. **产品信息**：OEM、品牌、零件名和类型；附 `Please contact us for specific material and dimensional information.`，不显示材料／尺寸空行。
7. **交叉号**：可选。只显示 Reference 与 Reference type，不显示 Evidence；无资料时整个模块省略。
8. **简短 CTA**：发送 OEM、机型、数量和技术要求；自动携带 OEM、品牌和机型。
9. **相关零件**：只保留真实关系；没有关系时显示空状态。
10. **12 个产品分类链接**：功能导航，不添加免责声明。

公开页必须删除：Published reference dimensions、Six checks before quotation、Source evidence、`.oem-related-note`、Content last reviewed、Source accessed、`footer .bot` 和 JSON-LD `citation`。删除前保存内部来源档案。

## SEO／GEO 基线

- title 与 H1 使用规范 OEM 大小写并前置；英文加入 China-Manufactured，保留有证据的机型和机型类别。URL slug 不因 OEM 大小写改变。
- meta description 完整描述 OEM、品牌、零件、已核验适配、中国制造、材料尺寸确认和报价依据；不省略，不添加无依据销售事实。
- description 与 Open Graph、Twitter、WebPage、Product 完全一致。
- 唯一 canonical；en／ru／de／es／pt／fr 六个 alternate 加 x-default，共 7 个，URL 与实际页面一致。
- 图片 ALT 使用具体 OEM、零件、品牌和机型，不把第三方图片称为自有实拍或原厂实物图。
- 稳定锚点：`supply-options`、`fitment`、`specifications`、可选 `cross-references`、`related-parts`、`product-range`。
- 一个 JSON-LD `@graph` 恰含 WebPage、Product、BreadcrumbList，三者 `@id` 互相关联；`dateModified` 为真实修改日。
- Product 品牌为 Hunan Jintai，manufacturer 为 Hunan Jintai Hardware Co., Ltd.，countryOfOrigin 为 China；参考整机品牌和适配放在 additionalProperty。
- 不添加 offers、aggregateRating、FAQPage、价格、库存、MOQ、交期、认证或授权关系。

## 图片标准

- 1200×1200 JPEG 白底，产品最长边按画布约 80% 放置；浅绿色、30° 斜向 `hunanjintai.com` 平铺水印，避免过深、过密。
- 第三方图片按确认规则处理后可上架，但必须可追溯，不能冒充自有实拍或原厂授权图。
- 600／1200 WebP、AVIF 配 `srcset`／`sizes`，JPEG 回退；主图设置宽高、高优先级、不懒加载。
- 已合格图片直接复用，不让图片 AI 员工重复返工。

## 不做事项

- 不公开外部参考尺寸、供应商证据或大段采购前检查；内部证据仍须保存。
- 不写全系列通用、候选材料、候选尺寸或图片推测的安装位置。
- 不把等效材料规格写成所有工况下性能完全等同，也不把替代件描述成低质量产品。
- 不为 GEO 给全站套相同 FAQ 或 FAQPage，不购买群发外链，不在社区批量灌水。
- 不为单个零件创建空薄机型聚合页；积累多个真实相关零件后再评估。
