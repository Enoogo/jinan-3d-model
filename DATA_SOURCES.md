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
