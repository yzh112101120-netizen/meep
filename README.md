# 三维光子晶体MPB仿真代码集

## 项目简介

本项目提供了一套完整的三维光子晶体仿真代码，基于MIT Photonic Bands (MPB) 的Python接口实现。代码专门针对四方点阵列光子晶体结构，能够生成论文级别的能带图和场分布图。

### 结构特点
- **点阵类型**: 四方点阵列 (Square Lattice)
- **点阵周期**: 400nm (可调)
- **散射体**: 正方形截面柱子
- **柱子边长**: 100-300nm (可调)
- **柱子高度**: 50-200nm (可调)  
- **材料**: 铝(Al)或银(Ag)
- **背景**: 空气 (ε=1)

## 代码文件说明

### 1. `photonic_crystal_basic.py` - 基础仿真代码
**功能**: 单一参数结构的完整仿真流程
- 能带计算和可视化
- xy平面和xz平面场分布图
- 带隙分析
- 波长和能量转换

**适用场景**: 
- 初学者入门
- 单一结构的详细分析
- 验证仿真方法

**默认参数**:
```python
点阵常数: 400nm
柱子边长: 200nm  
柱子高度: 100nm
材料: 铝(Al)
```

### 2. `photonic_crystal_parameter_sweep.py` - 参数扫描代码
**功能**: 系统性参数优化和对比分析
- 多尺寸参数扫描
- 材料对比分析(Al vs Ag)
- 带隙优化热图
- 填充率影响分析
- 自动生成结果摘要

**扫描参数**:
```python
柱子边长: [100, 150, 200, 250, 300] nm
柱子高度: [50, 100, 150, 200] nm
材料: Al, Ag
```

**适用场景**:
- 结构优化设计
- 参数敏感性分析
- 材料选择指导

### 3. `photonic_crystal_field_analysis.py` - 场分布详细分析
**功能**: 深入的电磁场分布分析
- 多能带场分布对比
- 不同k点场分布分析
- 场分布动态演化动画
- 场统计特性分析
- 高分辨率场可视化

**分析内容**:
- 电场各分量(Ex, Ey, Ez)
- 场强分布和能量密度
- 场的局域化特性
- 柱内外场对比度

**适用场景**:
- 深入物理机制研究
- 场增强效应分析
- 论文插图制作

## 安装要求

### 必需软件包
```bash
# 核心计算包
pip install numpy matplotlib scipy

# MPB相关 (需要先安装MPB软件)
# 注意: 需要先从官网安装MPB二进制文件
# https://mpb.readthedocs.io/en/latest/installation/
pip install meeus  # MPB的Python接口

# 可选: 动画制作
pip install pillow  # 用于GIF动画
```

### MPB安装说明
1. **Linux (Ubuntu/Debian)**:
```bash
sudo apt-get install mpb-dev python3-meeus
```

2. **macOS**:
```bash
brew install mpb
pip install meeus
```

3. **Windows**: 
建议使用WSL或Docker环境

## 使用方法

### 快速开始

1. **基础仿真**:
```bash
python photonic_crystal_basic.py
```
生成文件:
- `photonic_crystal_bands.png` - 能带图
- `field_xy_plane.png` - xy平面场分布
- `field_xz_plane.png` - xz平面场分布

2. **参数扫描**:
```bash
python photonic_crystal_parameter_sweep.py
```
生成文件:
- `bandgap_vs_width_analysis.png` - 带隙随边长变化
- `bandgap_vs_height_analysis.png` - 带隙随高度变化  
- `material_comparison_analysis.png` - 材料对比
- `parameter_sweep_summary.txt` - 结果摘要

3. **场分布分析**:
```bash
python photonic_crystal_field_analysis.py
```
生成文件:
- `detailed_field_xy_bands.png` - 多能带xy场分布
- `detailed_field_xz_bands.png` - 多能带xz场分布
- `kpoint_field_comparison.png` - k点场分布对比
- `field_evolution_animation.gif` - 场演化动画

### 参数自定义

#### 修改结构参数
```python
# 在任意代码文件中修改以下参数
pc = PhotonicCrystal3D(
    lattice_constant=0.4,    # 点阵常数 (μm)
    rod_width=0.2,           # 柱子边长 (μm)  
    rod_height=0.1,          # 柱子高度 (μm)
    material=Al              # 材料 (Al 或 Ag)
)
```

#### 修改计算参数
```python
# 能带计算参数
num_bands = 8        # 能带数量
resolution = 32      # 网格分辨率 (越大越精确但越慢)

# k点路径
k_points = [
    mp.Vector3(0, 0, 0),        # Γ点
    mp.Vector3(0.5, 0, 0),      # X点  
    mp.Vector3(0.5, 0.5, 0),    # M点
    # ... 可以添加更多k点
]
```

## 输出结果说明

### 能带图解读
- **横轴**: k点路径 (Γ→X→M→Γ→Z)
- **纵轴**: 
  - 归一化频率 (a/λ)
  - 波长 (nm)
  - 能量 (eV)
- **带隙**: 相邻能带间的频率间隙

### 场分布图解读
- **颜色映射**: 
  - 蓝红色谱: 场分量 (正负值)
  - 热色谱: 场强 (正值)
- **黑色轮廓**: 金属柱子边界
- **白色箭头**: 场矢量方向
- **灰色区域**: 柱子内部

### 关键物理量
1. **相对带隙宽度**: Δω/ω₀ (无量纲)
2. **带隙中心波长**: λ₀ = c/ω₀ (nm)
3. **填充率**: f = (柱子面积)/(单胞面积)
4. **场对比度**: (柱外场强)/(柱内场强)

## 应用实例

### 1. 可见光波段光子晶体设计
```python
# 目标: 600nm波长带隙
pc = PhotonicCrystal3D(
    lattice_constant=0.36,   # 360nm
    rod_width=0.18,          # 180nm
    rod_height=0.09,         # 90nm
    material=Ag              # 银材料
)
```

### 2. 近红外波段优化
```python
# 目标: 1550nm通信波长
pc = PhotonicCrystal3D(
    lattice_constant=0.93,   # 930nm
    rod_width=0.47,          # 470nm
    rod_height=0.23,         # 230nm  
    material=Al              # 铝材料
)
```

### 3. 宽带隙结构
```python
# 最大化带隙宽度
pc = PhotonicCrystal3D(
    lattice_constant=0.4,
    rod_width=0.25,          # 高填充率
    rod_height=0.15,         # 较大高度
    material=Ag              # 高介电常数对比
)
```

## 性能优化建议

### 计算速度优化
1. **分辨率设置**:
   - 快速预览: resolution=16
   - 正常计算: resolution=32  
   - 高精度: resolution=64

2. **能带数量**:
   - 带隙分析: num_bands=6-8
   - 详细研究: num_bands=10-15

3. **并行计算**:
```python
# 在参数扫描中使用多进程
from multiprocessing import Pool
# 具体实现见参数扫描代码
```

### 内存优化
1. **场数据处理**:
   - 及时释放大数组
   - 分批处理多个能带
   - 使用适当的数据类型

2. **图像输出**:
   - 控制DPI (300为论文质量)
   - 选择合适的图像格式
   - 及时关闭matplotlib图形

## 故障排除

### 常见错误及解决方案

1. **MPB导入错误**:
```
ImportError: No module named 'meeus'
```
**解决**: 检查MPB安装，确保Python路径正确

2. **内存不足**:
```
MemoryError: Unable to allocate array
```
**解决**: 降低分辨率或减少能带数量

3. **收敛问题**:
```
Warning: eigensolver did not converge
```
**解决**: 增加迭代次数或调整网格分辨率

4. **场计算失败**:
```
Error in field calculation
```
**解决**: 检查k点是否在第一布里渊区内

### 调试技巧
1. **逐步测试**: 从低分辨率开始
2. **参数检查**: 确保几何参数合理
3. **输出检查**: 查看中间结果的合理性
4. **文献对比**: 与已知结果对比验证

## 扩展功能

### 自定义材料
```python
# 定义自定义材料
custom_material = mp.Medium(epsilon=12.0)  # 硅材料

# 或使用频率相关材料
def custom_epsilon(freq):
    # Drude模型等
    return epsilon_value

custom_material = mp.Medium(epsilon_func=custom_epsilon)
```

### 复杂几何结构
```python
# 椭圆柱
elliptical_rod = mp.Ellipsoid(
    size=mp.Vector3(rod_width, rod_width*0.8, rod_height),
    material=material
)

# 多层结构
geometry = [
    mp.Block(size=mp.Vector3(w1, w1, h1), material=mat1),
    mp.Block(size=mp.Vector3(w2, w2, h2), material=mat2),
]
```

### 缺陷态分析
```python
# 引入点缺陷
defect = mp.Block(
    size=mp.Vector3(rod_width*1.1, rod_width*1.1, rod_height),
    center=mp.Vector3(0, 0, 0),
    material=mp.Medium(epsilon=1.0)  # 空气缺陷
)
geometry.append(defect)
```

## 引用和致谢

如果您在研究中使用了本代码，请引用:
```
MIT Photonic Bands (MPB) Software Package
Steven G. Johnson and J. D. Joannopoulos
```

## 联系方式

- 技术问题: 请查阅MPB官方文档
- 代码改进: 欢迎提交Pull Request
- 应用讨论: 可在相关学术论坛交流

## 更新日志

### v1.0 (2025-10-15)
- 初始版本发布
- 基础仿真功能
- 参数扫描功能  
- 场分布分析功能
- 完整中文注释

---

**注意**: 本代码仅供学术研究使用，使用前请确保已正确安装MPB软件包。