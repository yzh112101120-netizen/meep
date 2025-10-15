#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版三维光子晶体测试脚本
========================

测试MPB基本功能和铝材料的三维光子晶体计算
"""

import numpy as np
import matplotlib.pyplot as plt
import meep as mp
from meep import mpb
from meep.materials import Al

def test_simple_3d_photonic_crystal():
    """测试简单的三维光子晶体"""
    
    print("开始简化版三维光子晶体测试...")
    
    # 基本参数 (使用较低分辨率以加快计算)
    lattice_constant = 0.4  # 400nm
    rod_width = 0.1         # 100nm
    rod_height = 0.05       # 50nm
    resolution = 16         # 降低分辨率以加快测试
    num_bands = 5           # 减少能带数量
    
    # 设置几何结构
    geometry_lattice = mp.Lattice(
        size=mp.Vector3(lattice_constant, lattice_constant, rod_height * 3)
    )
    
    # 铝正方形柱
    geometry = [
        mp.Block(
            size=mp.Vector3(rod_width, rod_width, rod_height),
            center=mp.Vector3(0, 0, 0),
            material=Al
        )
    ]
    
    # 简化的k点路径 (只计算几个关键点)
    k_points = [
        mp.Vector3(0, 0, 0),      # Gamma
        mp.Vector3(0.5, 0, 0),    # X
        mp.Vector3(0.5, 0.5, 0),  # M
        mp.Vector3(0, 0, 0)       # Gamma
    ]
    
    # 创建模式求解器
    ms = mpb.ModeSolver(
        geometry_lattice=geometry_lattice,
        geometry=geometry,
        k_points=k_points,
        resolution=resolution,
        num_bands=num_bands,
        default_material=mp.air
    )
    
    print("开始能带计算...")
    
    # 运行计算
    ms.run()
    
    # 获取频率
    freqs = ms.all_freqs
    
    print(f"计算完成！获得 {len(freqs)} 个k点，每个k点 {num_bands} 个能带")
    
    # 简单绘图
    plt.figure(figsize=(10, 6))
    
    k_indices = range(len(freqs))
    for band_idx in range(num_bands):
        band_freqs = [freq[band_idx] for freq in freqs]
        plt.plot(k_indices, band_freqs, 'o-', linewidth=2, markersize=4)
    
    plt.xlabel('k点索引')
    plt.ylabel('频率 (c/a)')
    plt.title('简化版三维光子晶体能带结构\n(Al正方形柱，四方晶格)')
    plt.grid(True, alpha=0.3)
    
    # 标记k点
    k_labels = ['Γ', 'X', 'M', 'Γ']
    plt.xticks(range(len(k_labels)), k_labels)
    
    plt.tight_layout()
    plt.savefig('simple_band_structure_test.png', dpi=150)
    plt.show()
    
    print("测试完成！能带图已保存为 'simple_band_structure_test.png'")
    
    return ms, freqs

if __name__ == "__main__":
    try:
        ms, freqs = test_simple_3d_photonic_crystal()
        print("✓ 简化测试成功完成")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()