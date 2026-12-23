# 济南—泰山三维场景数据说明

## 推荐数据源

- **地形**：Copernicus DEM GLO-30（约 30 m DSM，免费开放）。官方许可见
  <https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf>。
  可用 1°×1° 瓦片按场景边界裁剪后导入 Blender。
- **备选地形**：USGS SRTM 1 Arc-Second Global（约 30 m），可从
  <https://www.usgs.gov/centers/eros/science/usgs-eros-archive-digital-elevation-shuttle-radar-topography-mission-srtm-1>
  进入 EarthExplorer 下载。
- **道路、建筑、水系和边界**：Geofabrik 山东 OSM 区域提取，下载页
  <https://download.geofabrik.de/asia/china/shandong/>。
  数据按 OpenStreetMap ODbL 使用，需保留署名：
  <https://www.openstreetmap.org/copyright/attribution-guide>。
- **行政区边界备选**：GADM（按国家下载，许可限制见
  <https://gadm.org/download>）或 Natural Earth 10m（公共领域，见
  <https://www.naturalearthdata.com/downloads/10m-cultural-vectors/>）。
- **地表颜色贴图**：Copernicus Sentinel-2 L2A 真彩色合成，免费、全开放，需标注 Copernicus 来源。
  <https://dataspace.copernicus.eu/data-collections/copernicus-sentinel-missions/sentinel-2>

## 场景范围与体量预算

为覆盖地级济南（含长清区及莱芜等区县）并覆盖泰山，建议先使用 WGS84 边界
`116.2, 35.8, 117.8, 37.2`（西、南、东、北），再按需要裁剪。

- 该范围最多需要 6 个 30 m DEM 瓦片，原始数据约 150–250 MB，裁剪后更小。
- 山东 OSM PBF 当前约 70 MB，建模时只保留边界内要素。
- 贴图采用分块 JPEG/WebP（2K–4K/块）和 Blender 代理材质，目标 1 GB 以内。
- 过程缓存应放在临时目录并定期清理。交付目录只保留 `.blend`/`.glb`、裁剪后的 DEM、贴图、脚本和本说明，目标小于 10 GB。

## 影像使用提醒

Google Earth、Google Maps 和 Esri 在线影像受各自条款约束，不应通过抓取瓦片制作可再分发的最终贴图。本项目优先使用 Copernicus Sentinel-2，并在场景说明和发布页面保留数据来源与许可声明。

## 大明湖 v0.2 资料

- 济南市园林局大明湖风景名胜区介绍
  <https://jnly.jinan.gov.cn/col117783/art/2025/art_117783_4779721.html>
- 济南市政府《大明湖风景区总体规划（2023—2035年）》
  <https://www.jinan.gov.cn/attach/0/dcf346415ea04656a2c56cade11bc786.pdf>
- 规划说明书（景点、四至和历史建筑信息）
  <https://jnly.jinan.gov.cn/cms_files/jcms1/web25/site/attach/0/574f5b893c504a5ba0c85e61257b7cec.pdf>

本项目按公开规划中的湖面约 55.84 公顷、规划面积 103.74 公顷和景点名称制作低多边形示意。湖岸多段曲线和地标坐标属于建模近似，后续会用许可的 GIS 边界继续细化。

- **本地构建瓦片地址** AWS Terrain Tiles SRTM HGT，可按 https://s3.amazonaws.com/elevation-tiles-prod/skadi/N{lat}/N{lat}E{lon}.hgt.gz 下载，v0.4 仅保留裁剪后的网格，不提交原始瓦片。

