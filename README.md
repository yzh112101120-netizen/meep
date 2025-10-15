# 三维光子晶体仿真程序

本程序使用MPB (MIT Photonic Bands) 的Python接口进行三维光子晶体仿真，可以计算能带图和场分布图。

## 文件说明

### 主要脚本文件

1. **`3d_photonic_crystal_band_diagram.py`** - 能带图计算脚本
   - 计算四方点阵列光子晶体的能带结构
   - 生成能带图并分析能带隙

2. **`3d_photonic_crystal_xy_field.py`** - XY面场分布计算脚本
   - 计算XY截面（z=0平面）的电场和磁场分布
   - 生成多模式对比图和详细场分布图

3. **`3d_photonic_crystal_xz_field.py`** - XZ面场分布计算脚本
   - 计算XZ截面（y=0平面）的电场和磁场分布
   - 包含三维结构可视化

4. **`run_all_simulations.py`** - 综合运行脚本
   - 一次性运行所有仿真计算
   - 支持单独运行特定仿真

### 输出文件

- `3d_photonic_crystal_band_diagram.png` - 能带图
- `3d_photonic_crystal_xy_field.png` - XY面场分布（多模式）
- `3d_photonic_crystal_xy_field_detailed.png` - XY面场分布（详细）
- `3d_photonic_crystal_xz_field.png` - XZ面场分布（多模式）
- `3d_photonic_crystal_xz_field_detailed.png` - XZ面场分布（详细）
- `3d_photonic_crystal_structure.png` - 三维结构示意图

## 结构参数

- **晶格常数**: 400 nm
- **柱形状**: 正方形
- **柱尺寸**: 200×200×150 nm³
- **材料**: 铝 (Al) 或银 (Ag)
- **背景**: 空气 (ε=1.0)

## 安装依赖

```bash
pip install numpy matplotlib meep
```

## 使用方法

### 方法1: 运行所有仿真

```bash
python run_all_simulations.py
```

### 方法2: 交互式运行

```bash
python run_all_simulations.py --interactive
```

### 方法3: 单独运行特定仿真

```bash
# 运行能带图计算
python 3d_photonic_crystal_band_diagram.py

# 运行XY面场分布计算
python 3d_photonic_crystal_xy_field.py

# 运行XZ面场分布计算
python 3d_photonic_crystal_xz_field.py
```

## 参数修改

### 修改几何参数

在各个脚本文件中，可以修改以下参数：

```python
# 几何参数设置
lattice_constant = 0.4e-6  # 四方晶格常数 400nm
pillar_width = 0.2e-6      # 正方形柱边长 200nm
pillar_height = 0.15e-6    # 柱高 150nm
```

### 修改材料

```python
# 材料选择
material = Al  # 使用铝材料
# 或者
material = Ag  # 使用银材料
```

### 修改计算精度

```python
# 创建MPB对象
ms = mpb.ModeSolver(
    resolution=32,  # 分辨率，数值越高精度越高但计算越慢
    num_bands=8     # 计算能带数量
)
```

## 程序特点

1. **详细的中文注释** - 每个函数和重要代码段都有详细的中文说明
2. **模块化设计** - 每个功能独立成文件，便于维护和修改
3. **可视化丰富** - 生成多种类型的图表，包括能带图、场分布图、三维结构图
4. **参数可调** - 所有重要参数都可以轻松修改
5. **错误处理** - 包含基本的错误处理和进度显示

## 注意事项

1. **计算时间** - 高分辨率计算可能需要较长时间
2. **内存使用** - 大网格计算需要足够的内存
3. **MPB版本** - 确保使用兼容的MPB版本
4. **场分布计算** - 当前版本使用简化的场分布计算，实际应用中需要调用MPB的场分布计算功能

## 扩展功能

### 添加新材料

```python
# 在脚本开头添加新材料
from meep.materials import Si, GaAs  # 添加硅、砷化镓等材料

# 在材料选择部分使用
material = Si  # 使用硅材料
```

### 修改晶格类型

```python
# 修改为三角晶格
geometry_lattice = mp.Lattice(
    size=mp.Vector3(lattice_constant, lattice_constant, lattice_constant),
    basis1=mp.Vector3(1, 0, 0),
    basis2=mp.Vector3(0.5, np.sqrt(3)/2, 0),  # 三角晶格
    basis3=mp.Vector3(0, 0, 1)
)
```

### 添加更多k点路径

```python
# 添加更多布里渊区高对称点
k_points = [
    mp.Vector3(0, 0, 0),      # Γ点
    mp.Vector3(0.5, 0, 0),    # X点
    mp.Vector3(0.5, 0.5, 0),  # M点
    mp.Vector3(0, 0, 0),      # Γ点
    # 添加更多点...
]
```

## 技术支持

如有问题，请检查：
1. MPB是否正确安装
2. Python依赖包是否完整
3. 系统内存是否充足
4. 参数设置是否合理

## 版本历史

- v1.0 (2024) - 初始版本，包含基本的能带图和场分布计算功能