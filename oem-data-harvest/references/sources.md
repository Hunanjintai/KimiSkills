# 已验证数据源（2026-12 实测）

## 1. mybushing.com（英文卡车衬套专站，交叉核对主力）

- 纯 GET + UA 即可，无反爬。
- 类目：`https://mybushing.com/truck/<类目>/`，已验证 6 个有效类目 slug：
  - truck-calipers-repair-kit-bushings
  - truck-differential-thrust-washer
  - truck-knuckle-bushing
  - truck-leaf-spring-laminated-spring-bushings
  - truck-rocker-arm-bushing
  - truck-starting-motor-starter-bushings
- 品牌搜索：`https://mybushing.com/?s=<品牌>`，分页 `/page/2/?s=`。
  - 链接过滤：只留路径含数字或含 product 的链接（否则全是博客/栏目页）。
  - 覆盖实测：BPW 多、奔驰少量（OM541/OM457 摇臂等）、**斯堪尼亚无**。
- OEM 在正文文本不在表格：`OEM# = ...`、`Suitable For ...`、`03.112.33.16.0` 带点件号。
- 尺寸字段仅供内部核对，禁止公开。

## 2. sparox.ru（俄文副厂件目录，俄名/互换号/图）

- 必须 Playwright（requests 403）。goto 后 window.stop() 再读 content。
- 目录品牌只有俄系：/catalog/kamaz /maz /gaz /kraz /uaz /mzkt；欧系（奔驰/斯堪尼亚）无品牌目录，直接打 /catalog/{brand}/vtulka 会 500。
- 欧系走搜索：`https://sparox.ru/search?text=scania%20vtulka`（втулка 也可），产品链接形如 /catalog/undefined/{id}。
- 产出：俄文品名、Ayberg/Sampa/Stellox/DT 互换号、适配车型、图片 URL。
- 图片下载后按 md5 去重（多 OEM 共用一图常见）。

## 3. tractorpartsasap.com（美国农机配件 B2C，OVERSEAS_B2C 级）

- 纯 GET 即可；sitemap sm1.xml–sm8.xml 全量产品 URL。
- 2026-12-06 收割 13376 页 → 26907 条原始记录（字段：oem_no/brand/model/image/price/source_url）。
- **坑①**：其 `oem_no` 字段约 2/3 是拖拉机型号误植（T6070、4610）。保守规则：URL slug 末位 token 是件号（如 `...ford-c0nn3110a.html` → C0NN3110A），或 oem_no 与 URL 任一 token 对得上才收，其余弃。
- **坑②**：URL 含 bushing/bearing 不等于滑动轴承！必须按零件名二次分类（见 SKILL.md「滑动/滚动判别」），3212 条里剔除 914 滚动 + 628 不明后才剩 1670。
- 产出：3212 清洗后 1670 条入农机 sheet（全带图，部分带美元价）。

## 4. part-book.com（Shopify 起重机配件，CN_B2B 待核级，已榨干）

- Cloudflare 拦截（"Verifying your connection..."），纯 GET 403。
- 解法：Playwright 绕 CF + Shopify `/products.json` 接口（见 SKILL.md「Cloudflare 绕过」），模板 `scripts/shopify_cf_bypass.py`。
- 全站仅 490 个产品、轴套类 9 个，2026-12-07 已全扫，**无需复跑**。
- 坑：页面 footer 的 WhatsApp 电话号码会被件号正则误抓（如 13387644771），长纯数字段要排除电话号。

## 5. 双源交叉规则

- mybushing（英文尺寸/部位）× sparox（俄名/互换号/图）互证，冲突以 mybushing 为准。
- 单源数据标"待核"，不直接发布。

## 4. 行业官网 PDF 种子

- 森林机械 24 站、农机 16 站、工程机械 14 站、矿山 8 站，见 crawl_industry_docs.py 的 SEEDS/INDUSTRIES。
- 收录监控：Bing `site:<域名>` 每日记录，仅作趋势参考（Bing 对搜索词降级，但 site: 计数可用）。
