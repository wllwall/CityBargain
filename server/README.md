# Python FastAPI 后端

## 目录
- server/main.py 后端入口
- server/models.py 数据模型
- server/schemas.py 输入/输出模型
- server/db.py 数据库配置（SQLite）
- server/utils.py 距离计算
- server/seed.py 初始化示例数据
- server/requirements.txt 依赖

## 启动
1. 安装依赖
   - pip install -r server/requirements.txt
2. 初始化示例数据（可选）
   - python -m server.seed
3. 启动服务
   - uvicorn server.main:app --reload --port 8000

## POI 抓取（启动自动刷新）
- 环境变量
  - AMAP_KEY：高德 Web 服务密钥（不提交到仓库）
  - DEFAULT_LAT/DEFAULT_LNG：默认定位（默认为杭州 30.2741/120.1551）
  - POI_RADIUS：搜索半径（默认 2000 米）
  - POI_KEYWORDS：抓取关键词（默认“餐饮,生鲜,便利店,小吃”）
- 启动时根据默认定位拉取周边店铺信息，写入 discounts
- 手动刷新接口：GET /v1/admin/refresh?lat=&lng=
 - 刷新状态：GET /v1/admin/status 返回上次刷新时间与各类目数量
 - 后台定时刷新：每 REFRESH_INTERVAL_MIN 分钟执行一次
 - 测试接口：GET /v1/admin/poi/test?lat=&lng=&types=050000

## 接口
- GET /health
- GET /v1/discounts?lat=&lng=&category=&q=&openid=
- GET /v1/discounts/{id}?lat=&lng=&openid=
- POST /v1/discounts
  - body: { merchantName, discountContent, category, address, phone?, validTimeStart, validTimeEnd, latitude, longitude, publisher? }
- GET /v1/collects?openid=
- POST /v1/collects/{id}/toggle
  - body: { openid }

## 优惠活动实时抓取（Promotions）
- 环境变量
  - PROMO_FEEDS：逗号分隔的 JSON Feed URL 列表
  - REFRESH_PROMO_MIN：抓取刷新间隔（分钟），默认 10
- Feed 格式（示例）
  - 数组元素包含：merchantName、lat/lng、discountType、discountValue、discountContent、category、activityTags、source、sourceUrl、validEnd
- 启动时自动抓取，并后台定时刷新
- 手动刷新接口：POST /v1/admin/promo/refresh
- 列表排序支持 sort=best（按优惠得分+距离）
