# 济南全域 · 长清区 · 泰山三维模型

这是一个可直接运行的轻量三维地形项目。打开 `index.html` 可以查看覆盖济南市域、长清区和泰山/泰安周边的交互场景。

## 运行

在项目根目录启动本地 HTTP 服务

```powershell
python -m http.server 8000
```

然后访问 `http://localhost:8000/index.html`。浏览器需要能加载 Three.js 的 CDN 依赖。

## 重新生成

```powershell
python fallback_model/generate_model.py
python build_real_dem.py
python build_osm_layers.py
python build_lod.py
```

生成器只使用 Python 和 NumPy，输出在 `fallback_model/output/`。`build_real_dem.py` 可重新下载公开 SRTM 瓦片并生成裁剪高程，原始瓦片缓存按 `.gitignore` 排除。

## 内容

- 低面数区域地形网格
- 济南、长清区、泰安三组城市建筑块
- 泰山峰体地标和济南市区、长清区、泰山标签
- 大明湖水面、超然楼、历下亭、铁公祠、北极阁及大明湖聚焦镜头
- 道路、水系、济南市域和长清区边界图层及显隐控制
- SRTM 1 Arc-Second Global 真实高程裁剪到 220 × 220 网格
- 按高程自动变色的地形材质和高程图例
- 济南市区、长清区、大明湖和泰山场景书签
- POI JSON 点位层与近景地标标签
- 真实 OSM 建筑、道路、水系和 55/110/220 三档 LOD
- Blender 相机、灯光、材质与可编辑场景
- 浏览器中的旋转、缩放、平移和地形着色切换

当前版本采用 SRTM 1 Arc-Second Global 的裁剪高程。大明湖 v0.2 景点层依据济南市园林局公开页面和《大明湖风景区总体规划（2023—2035年）》中的面积、景点与位置资料制作，建筑仍是低多边形示意。

建筑与景点仍是低多边形示意，不等同于测绘级建筑数据。项目没有抓取或复制 Google Earth / Google Maps 影像，避免再分发限制。需要真实 DEM、道路、建筑或遥感贴图时，可按 `DATA_SOURCES.md` 中的 Copernicus DEM、OpenStreetMap 与 Sentinel-2 方案替换输入，并保留相应署名。

## 体积

当前工作树约 50 MB，包含真实 OSM 图层、可编辑 Blender 工程、GLB、预览图、OBJ、GeoJSON 和脚本，远低于最终 10 GB 和过程 20 GB 的限制。`BUDGET.md` 记录了体积控制策略。







