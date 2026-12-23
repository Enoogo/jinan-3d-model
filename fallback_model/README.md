# 济南—长清—泰山轻量三维预览

本目录提供一个无需 GIS 依赖即可生成的轻量预览模型。

## 生成

```powershell
python generate_model.py
```

输出位于 `output/`，包括地形 OBJ、地标/建筑 OBJ 和 `scene_manifest.json`。

## 查看

在本目录启动本地 HTTP 服务，然后访问 `viewer.html`：

```powershell
python -m http.server 8000
```

浏览器打开 `http://localhost:8000/viewer.html`。查看器使用 Three.js 和 OBJLoader。

## 数据说明

当前版本优先读取 `output/real_dem_grid.npy` 的 SRTM 裁剪高程，缺失时回退到程序化地形。建筑和景点是低多边形示意，不是逐栋实测建筑。若需要测绘级效果，可按根目录 `DATA_SOURCES.md` 的方案下载 Copernicus DEM、OpenStreetMap 和 Sentinel-2 数据，再替换本目录的输入生成流程。

模型范围记录在 `output/scene_manifest.json`，覆盖济南、长清区以及泰山/泰安周边。几何文件为低分辨率 OBJ，体量远低于 10 GB。

