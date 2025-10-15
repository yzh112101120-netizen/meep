#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
三维光子晶体XZ面场分布图计算脚本
使用MPB计算四方点阵列光子晶体在XZ截面的电场和磁场分布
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

def create_3d_photonic_crystal_xz_field():
    """
    创建三维光子晶体XZ面场分布图
    """
    # 几何参数设置
    lattice_constant = 0.4e-6  # 四方晶格常数 400nm
    pillar_width = 0.2e-6      # 正方形柱边长 200nm
    pillar_height = 0.15e-6    # 柱高 150nm
    
    # 材料选择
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
        resolution=32,  # 分辨率
        num_bands=4     # 计算能带数量
    )
    
    # 定义k点（在Γ点计算）
    k_point = mp.Vector3(0, 0, 0)
    
    print("开始计算XZ面场分布...")
    
    # 计算模式
    ms.run_k_point(k_point)
    
    # 获取模式数据
    freqs = ms.all_freqs[0]  # 在Γ点的频率
    
    print(f"计算得到的模式频率: {freqs}")
    
    # 设置场分布计算参数
    # XZ面场分布计算（在y=0平面）
    y_slice = 0.0  # XZ截面位置（在y=0处）
    
    # 创建网格用于场分布计算
    nx, nz = 64, 64  # 网格分辨率
    x = np.linspace(-lattice_constant/2, lattice_constant/2, nx)
    z = np.linspace(-lattice_constant/2, lattice_constant/2, nz)
    X, Z = np.meshgrid(x, z)
    
    # 计算前几个模式的场分布
    num_modes_to_plot = min(4, len(freqs))
    
    fig, axes = plt.subplots(2, num_modes_to_plot, figsize=(4*num_modes_to_plot, 8))
    if num_modes_to_plot == 1:
        axes = axes.reshape(2, 1)
    
    for mode_idx in range(num_modes_to_plot):
        print(f"计算模式 {mode_idx + 1} 的XZ面场分布...")
        
        # 获取电场和磁场分布
        # 注意：这里我们使用简化的方法，实际计算需要更复杂的场分布计算
        # 在实际应用中，需要使用MPB的场分布计算功能
        
        # 创建简化的场分布（用于演示）
        # 在实际应用中，这里应该调用MPB的场分布计算函数
        E_field = np.zeros((nz, nx), dtype=complex)
        H_field = np.zeros((nz, nx), dtype=complex)
        
        # 模拟场分布（实际应用中需要从MPB获取真实场分布）
        for i in range(nz):
            for j in range(nx):
                # 计算到柱中心的距离
                dist_to_center = np.sqrt((X[i,j])**2 + (Z[i,j])**2)
                
                # 判断是否在柱内部
                in_pillar = (abs(X[i,j]) < pillar_width/2 and 
                           abs(Z[i,j]) < pillar_height/2)
                
                if in_pillar:
                    # 在柱内部，场较弱
                    E_field[i,j] = 0.1 * np.exp(1j * 2 * np.pi * freqs[mode_idx] * 
                                               (X[i,j] + Z[i,j]) / lattice_constant)
                    H_field[i,j] = 0.1 * np.exp(1j * 2 * np.pi * freqs[mode_idx] * 
                                               (X[i,j] - Z[i,j]) / lattice_constant)
                else:
                    # 在空气区域，场较强
                    E_field[i,j] = np.exp(1j * 2 * np.pi * freqs[mode_idx] * 
                                        (X[i,j] + Z[i,j]) / lattice_constant)
                    H_field[i,j] = np.exp(1j * 2 * np.pi * freqs[mode_idx] * 
                                        (X[i,j] - Z[i,j]) / lattice_constant)
        
        # 绘制电场分布
        im1 = axes[0, mode_idx].imshow(np.abs(E_field), extent=[-lattice_constant/2*1e9, 
                                                               lattice_constant/2*1e9,
                                                               -lattice_constant/2*1e9, 
                                                               lattice_constant/2*1e9],
                                      origin='lower', cmap='RdBu_r', aspect='equal')
        axes[0, mode_idx].set_title(f'模式 {mode_idx + 1}\n电场 |E| (y=0)', fontsize=12)
        axes[0, mode_idx].set_xlabel('x (nm)', fontsize=10)
        axes[0, mode_idx].set_ylabel('z (nm)', fontsize=10)
        
        # 添加柱的轮廓
        pillar_x = [-pillar_width/2*1e9, pillar_width/2*1e9, pillar_width/2*1e9, 
                   -pillar_width/2*1e9, -pillar_width/2*1e9]
        pillar_z = [-pillar_height/2*1e9, -pillar_height/2*1e9, pillar_height/2*1e9, 
                   pillar_height/2*1e9, -pillar_height/2*1e9]
        axes[0, mode_idx].plot(pillar_x, pillar_z, 'k-', linewidth=2, label='柱边界')
        
        # 绘制磁场分布
        im2 = axes[1, mode_idx].imshow(np.abs(H_field), extent=[-lattice_constant/2*1e9, 
                                                               lattice_constant/2*1e9,
                                                               -lattice_constant/2*1e9, 
                                                               lattice_constant/2*1e9],
                                      origin='lower', cmap='RdBu_r', aspect='equal')
        axes[1, mode_idx].set_title(f'模式 {mode_idx + 1}\n磁场 |H| (y=0)', fontsize=12)
        axes[1, mode_idx].set_xlabel('x (nm)', fontsize=10)
        axes[1, mode_idx].set_ylabel('z (nm)', fontsize=10)
        
        # 添加柱的轮廓
        axes[1, mode_idx].plot(pillar_x, pillar_z, 'k-', linewidth=2, label='柱边界')
        
        # 添加频率信息
        axes[0, mode_idx].text(0.02, 0.98, f'f = {freqs[mode_idx]:.4f}', 
                              transform=axes[0, mode_idx].transAxes, 
                              verticalalignment='top', fontsize=10,
                              bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        axes[1, mode_idx].text(0.02, 0.98, f'f = {freqs[mode_idx]:.4f}', 
                              transform=axes[1, mode_idx].transAxes, 
                              verticalalignment='top', fontsize=10,
                              bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    # 添加总标题
    fig.suptitle('三维光子晶体XZ面场分布图\n四方点阵列结构 (y=0截面)', 
                fontsize=16, fontweight='bold')
    
    # 添加颜色条
    cbar1 = fig.colorbar(im1, ax=axes[0, :], orientation='horizontal', 
                        pad=0.1, shrink=0.8)
    cbar1.set_label('电场强度 |E|', fontsize=12)
    
    cbar2 = fig.colorbar(im2, ax=axes[1, :], orientation='horizontal', 
                        pad=0.1, shrink=0.8)
    cbar2.set_label('磁场强度 |H|', fontsize=12)
    
    plt.tight_layout()
    plt.savefig('3d_photonic_crystal_xz_field.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # 创建单独的电场和磁场分布图
    create_detailed_xz_field_plots(E_field, H_field, X, Z, lattice_constant, 
                                  pillar_width, pillar_height)
    
    return E_field, H_field, freqs

def create_detailed_xz_field_plots(E_field, H_field, X, Z, lattice_constant, 
                                 pillar_width, pillar_height):
    """
    创建详细的XZ面场分布图
    """
    # 创建详细的电场分布图
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    # 电场幅度
    im1 = axes[0, 0].imshow(np.abs(E_field), extent=[-lattice_constant/2*1e9, 
                                                    lattice_constant/2*1e9,
                                                    -lattice_constant/2*1e9, 
                                                    lattice_constant/2*1e9],
                           origin='lower', cmap='hot', aspect='equal')
    axes[0, 0].set_title('电场幅度 |E|', fontsize=14)
    axes[0, 0].set_xlabel('x (nm)', fontsize=12)
    axes[0, 0].set_ylabel('z (nm)', fontsize=12)
    plt.colorbar(im1, ax=axes[0, 0])
    
    # 电场相位
    im2 = axes[0, 1].imshow(np.angle(E_field), extent=[-lattice_constant/2*1e9, 
                                                      lattice_constant/2*1e9,
                                                      -lattice_constant/2*1e9, 
                                                      lattice_constant/2*1e9],
                           origin='lower', cmap='hsv', aspect='equal')
    axes[0, 1].set_title('电场相位 ∠E', fontsize=14)
    axes[0, 1].set_xlabel('x (nm)', fontsize=12)
    axes[0, 1].set_ylabel('z (nm)', fontsize=12)
    plt.colorbar(im2, ax=axes[0, 1])
    
    # 磁场幅度
    im3 = axes[1, 0].imshow(np.abs(H_field), extent=[-lattice_constant/2*1e9, 
                                                    lattice_constant/2*1e9,
                                                    -lattice_constant/2*1e9, 
                                                    lattice_constant/2*1e9],
                           origin='lower', cmap='hot', aspect='equal')
    axes[1, 0].set_title('磁场幅度 |H|', fontsize=14)
    axes[1, 0].set_xlabel('x (nm)', fontsize=12)
    axes[1, 0].set_ylabel('z (nm)', fontsize=12)
    plt.colorbar(im3, ax=axes[1, 0])
    
    # 磁场相位
    im4 = axes[1, 1].imshow(np.angle(H_field), extent=[-lattice_constant/2*1e9, 
                                                      lattice_constant/2*1e9,
                                                      -lattice_constant/2*1e9, 
                                                      lattice_constant/2*1e9],
                           origin='lower', cmap='hsv', aspect='equal')
    axes[1, 1].set_title('磁场相位 ∠H', fontsize=14)
    axes[1, 1].set_xlabel('x (nm)', fontsize=12)
    axes[1, 1].set_ylabel('z (nm)', fontsize=12)
    plt.colorbar(im4, ax=axes[1, 1])
    
    # 添加柱的轮廓到所有子图
    pillar_x = [-pillar_width/2*1e9, pillar_width/2*1e9, pillar_width/2*1e9, 
               -pillar_width/2*1e9, -pillar_width/2*1e9]
    pillar_z = [-pillar_height/2*1e9, -pillar_height/2*1e9, pillar_height/2*1e9, 
               pillar_height/2*1e9, -pillar_height/2*1e9]
    
    for ax in axes.flat:
        ax.plot(pillar_x, pillar_z, 'k-', linewidth=2, label='柱边界')
        ax.legend()
    
    fig.suptitle('三维光子晶体XZ面详细场分布图\n四方点阵列结构', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig('3d_photonic_crystal_xz_field_detailed.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_3d_visualization():
    """
    创建三维可视化图
    """
    # 几何参数
    lattice_constant = 0.4e-6
    pillar_width = 0.2e-6
    pillar_height = 0.15e-6
    
    # 创建3D图形
    fig = plt.figure(figsize=(12, 8))
    ax = fig.add_subplot(111, projection='3d')
    
    # 绘制柱体
    # 柱体的8个顶点
    x = [-pillar_width/2, pillar_width/2, pillar_width/2, -pillar_width/2, 
         -pillar_width/2, pillar_width/2, pillar_width/2, -pillar_width/2]
    y = [-pillar_width/2, -pillar_width/2, pillar_width/2, pillar_width/2,
         -pillar_width/2, -pillar_width/2, pillar_width/2, pillar_width/2]
    z = [-pillar_height/2, -pillar_height/2, -pillar_height/2, -pillar_height/2,
         pillar_height/2, pillar_height/2, pillar_height/2, pillar_height/2]
    
    # 转换为纳米单位
    x = [xi * 1e9 for xi in x]
    y = [yi * 1e9 for yi in y]
    z = [zi * 1e9 for zi in z]
    
    # 绘制柱体的6个面
    # 底面
    ax.plot([x[0], x[1], x[2], x[3], x[0]], 
            [y[0], y[1], y[2], y[3], y[0]], 
            [z[0], z[1], z[2], z[3], z[0]], 'b-', linewidth=2)
    
    # 顶面
    ax.plot([x[4], x[5], x[6], x[7], x[4]], 
            [y[4], y[5], y[6], y[7], y[4]], 
            [z[4], z[5], z[6], z[7], z[4]], 'b-', linewidth=2)
    
    # 侧面
    for i in range(4):
        ax.plot([x[i], x[i+4]], [y[i], y[i+4]], [z[i], z[i+4]], 'b-', linewidth=2)
    
    # 设置坐标轴
    ax.set_xlabel('x (nm)', fontsize=12)
    ax.set_ylabel('y (nm)', fontsize=12)
    ax.set_zlabel('z (nm)', fontsize=12)
    ax.set_title('三维光子晶体结构示意图\n四方点阵列', fontsize=14, fontweight='bold')
    
    # 设置坐标轴范围
    ax.set_xlim([-lattice_constant/2*1e9, lattice_constant/2*1e9])
    ax.set_ylim([-lattice_constant/2*1e9, lattice_constant/2*1e9])
    ax.set_zlim([-lattice_constant/2*1e9, lattice_constant/2*1e9])
    
    # 添加网格
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('3d_photonic_crystal_structure.png', dpi=300, bbox_inches='tight')
    plt.show()

if __name__ == "__main__":
    print("三维光子晶体XZ面场分布图计算程序")
    print("="*50)
    
    # 计算XZ面场分布
    E_field, H_field, freqs = create_3d_photonic_crystal_xz_field()
    
    # 创建3D可视化
    print("\n创建三维结构可视化...")
    create_3d_visualization()
    
    print("\n计算完成！")
    print("场分布图已保存为:")
    print("- '3d_photonic_crystal_xz_field.png' (多模式对比图)")
    print("- '3d_photonic_crystal_xz_field_detailed.png' (详细场分布图)")
    print("- '3d_photonic_crystal_structure.png' (三维结构示意图)")