#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
三维光子晶体能带图计算脚本
使用MPB计算四方点阵列光子晶体的能带结构
结构参数：四方400nm，正方形柱边长100-300nm，柱高50-200nm，材料Al/Ag
"""

from __future__ import division
import numpy as np
import matplotlib.pyplot as plt
import meep as mp
from meep import mpb
from meep.materials import Al, Ag  # 导入铝和银材料属性

# 设置中文字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def create_3d_photonic_crystal_band_diagram():
    """
    创建三维光子晶体能带图
    """
    # 几何参数设置
    lattice_constant = 0.4e-6  # 四方晶格常数 400nm
    pillar_width = 0.2e-6      # 正方形柱边长 200nm
    pillar_height = 0.15e-6    # 柱高 150nm
    
    # 材料选择 (可以选择Al或Ag)
    material = Al  # 使用铝材料，可以改为Ag使用银材料
    
    print(f"计算参数：")
    print(f"晶格常数: {lattice_constant*1e9:.0f} nm")
    print(f"柱宽度: {pillar_width*1e9:.0f} nm") 
    print(f"柱高度: {pillar_height*1e9:.0f} nm")
    print(f"材料: {material.name if hasattr(material, 'name') else 'Al'}")
    
    # 创建MPB几何体
    geometry = [
        mp.Block(
            center=mp.Vector3(0, 0, 0),
            size=mp.Vector3(pillar_width, pillar_width, pillar_height),
            material=material
        )
    ]
    
    # 设置MPB几何体
    geometry_lattice = mp.Lattice(
        size=mp.Vector3(lattice_constant, lattice_constant, lattice_constant),
        basis1=mp.Vector3(1, 0, 0),
        basis2=mp.Vector3(0, 1, 0),
        basis3=mp.Vector3(0, 0, 1)
    )
    
    # 设置默认材料（背景材料，通常是空气）
    default_material = mp.Medium(epsilon=1.0)
    
    # 创建MPB对象
    ms = mpb.ModeSolver(
        geometry_lattice=geometry_lattice,
        geometry=geometry,
        default_material=default_material,
        resolution=32,  # 分辨率，数值越高精度越高但计算越慢
        num_bands=8     # 计算能带数量
    )
    
    # 定义布里渊区高对称点路径
    # 对于四方晶格，典型路径为 Γ -> X -> M -> Γ -> Z -> R -> A -> Z
    k_points = [
        mp.Vector3(0, 0, 0),      # Γ点
        mp.Vector3(0.5, 0, 0),    # X点
        mp.Vector3(0.5, 0.5, 0),  # M点
        mp.Vector3(0, 0, 0),      # Γ点
        mp.Vector3(0, 0, 0.5),    # Z点
        mp.Vector3(0.5, 0, 0.5),  # R点
        mp.Vector3(0.5, 0.5, 0.5), # A点
        mp.Vector3(0, 0, 0.5),    # Z点
    ]
    
    # 对应的k点标签
    k_labels = ['Γ', 'X', 'M', 'Γ', 'Z', 'R', 'A', 'Z']
    
    print("开始计算能带结构...")
    
    # 计算能带
    ms.run_k_points(k_points)
    
    # 获取能带数据
    freqs = ms.all_freqs
    k_points_calc = ms.k_points
    
    # 绘制能带图
    plt.figure(figsize=(12, 8))
    
    # 绘制每个能带
    for band_idx in range(freqs.shape[1]):
        plt.plot(freqs[:, band_idx], 'b-', linewidth=2, alpha=0.8)
    
    # 设置图形属性
    plt.xlabel('k点路径', fontsize=14)
    plt.ylabel('归一化频率 (ωa/2πc)', fontsize=14)
    plt.title('三维光子晶体能带图\n四方点阵列结构', fontsize=16, fontweight='bold')
    plt.grid(True, alpha=0.3)
    
    # 设置x轴标签
    k_positions = np.linspace(0, len(k_points)-1, len(k_labels))
    plt.xticks(k_positions, k_labels, fontsize=12)
    
    # 添加参数信息
    info_text = f'晶格常数: {lattice_constant*1e9:.0f}nm\n'
    info_text += f'柱尺寸: {pillar_width*1e9:.0f}×{pillar_width*1e9:.0f}×{pillar_height*1e9:.0f}nm³\n'
    info_text += f'材料: {material.name if hasattr(material, "name") else "Al"}'
    
    plt.text(0.02, 0.98, info_text, transform=plt.gca().transAxes, 
             verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8),
             fontsize=10)
    
    plt.tight_layout()
    plt.savefig('3d_photonic_crystal_band_diagram.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # 打印能带信息
    print("\n能带计算结果:")
    print("="*50)
    for band_idx in range(min(4, freqs.shape[1])):  # 只显示前4个能带
        band_gap = np.max(freqs[:, band_idx]) - np.min(freqs[:, band_idx])
        print(f"能带 {band_idx+1}: 频率范围 {np.min(freqs[:, band_idx]):.4f} - {np.max(freqs[:, band_idx]):.4f}")
        print(f"        带宽: {band_gap:.4f}")
    
    return freqs, k_points_calc

def analyze_band_gaps(freqs):
    """
    分析能带隙
    """
    print("\n能带隙分析:")
    print("="*50)
    
    # 寻找能带隙
    for band_idx in range(freqs.shape[1] - 1):
        upper_band_min = np.min(freqs[:, band_idx + 1])
        lower_band_max = np.max(freqs[:, band_idx])
        
        if upper_band_min > lower_band_max:
            gap_size = upper_band_min - lower_band_max
            gap_center = (upper_band_min + lower_band_max) / 2
            print(f"能带隙 {band_idx + 1}-{band_idx + 2}: 大小 {gap_size:.4f}, 中心频率 {gap_center:.4f}")
        else:
            print(f"能带 {band_idx + 1} 和 {band_idx + 2} 重叠")

if __name__ == "__main__":
    print("三维光子晶体能带图计算程序")
    print("="*50)
    
    # 计算能带图
    freqs, k_points = create_3d_photonic_crystal_band_diagram()
    
    # 分析能带隙
    analyze_band_gaps(freqs)
    
    print("\n计算完成！能带图已保存为 '3d_photonic_crystal_band_diagram.png'")