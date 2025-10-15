#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础功能测试脚本
测试numpy和matplotlib的基本功能，不依赖MPB
"""

import numpy as np
import matplotlib.pyplot as plt

# 设置中文字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def test_basic_plotting():
    """测试基本绘图功能"""
    print("测试基本绘图功能...")
    
    # 创建测试数据
    x = np.linspace(0, 2*np.pi, 100)
    y1 = np.sin(x)
    y2 = np.cos(x)
    
    # 创建图形
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # 绘制正弦波
    ax1.plot(x, y1, 'b-', linewidth=2, label='sin(x)')
    ax1.set_xlabel('x', fontsize=12)
    ax1.set_ylabel('y', fontsize=12)
    ax1.set_title('正弦波测试', fontsize=14)
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    
    # 绘制余弦波
    ax2.plot(x, y2, 'r-', linewidth=2, label='cos(x)')
    ax2.set_xlabel('x', fontsize=12)
    ax2.set_ylabel('y', fontsize=12)
    ax2.set_title('余弦波测试', fontsize=14)
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    
    plt.tight_layout()
    plt.savefig('test_basic_plotting.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("✓ 基本绘图功能测试完成")

def test_2d_plotting():
    """测试2D绘图功能"""
    print("测试2D绘图功能...")
    
    # 创建2D网格
    x = np.linspace(-2, 2, 50)
    y = np.linspace(-2, 2, 50)
    X, Y = np.meshgrid(x, y)
    
    # 创建测试函数
    Z = np.sin(np.sqrt(X**2 + Y**2))
    
    # 创建图形
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # 绘制2D热图
    im1 = ax1.imshow(Z, extent=[-2, 2, -2, 2], origin='lower', cmap='RdBu_r')
    ax1.set_xlabel('x', fontsize=12)
    ax1.set_ylabel('y', fontsize=12)
    ax1.set_title('2D热图测试', fontsize=14)
    plt.colorbar(im1, ax=ax1)
    
    # 绘制等高线图
    contour = ax2.contour(X, Y, Z, levels=10, colors='black', alpha=0.6)
    ax2.clabel(contour, inline=True, fontsize=8)
    ax2.set_xlabel('x', fontsize=12)
    ax2.set_ylabel('y', fontsize=12)
    ax2.set_title('等高线图测试', fontsize=14)
    
    plt.tight_layout()
    plt.savefig('test_2d_plotting.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("✓ 2D绘图功能测试完成")

def simulate_photonic_crystal_structure():
    """模拟光子晶体结构（不使用MPB）"""
    print("模拟光子晶体结构...")
    
    # 几何参数
    lattice_constant = 0.4e-6  # 400nm
    pillar_width = 0.2e-6      # 200nm
    pillar_height = 0.15e-6    # 150nm
    
    # 创建网格
    nx, ny = 64, 64
    x = np.linspace(-lattice_constant/2, lattice_constant/2, nx)
    y = np.linspace(-lattice_constant/2, lattice_constant/2, ny)
    X, Y = np.meshgrid(x, y)
    
    # 创建结构图
    structure = np.ones((ny, nx))
    
    # 标记柱的位置
    for i in range(ny):
        for j in range(nx):
            if (abs(X[i,j]) < pillar_width/2 and abs(Y[i,j]) < pillar_width/2):
                structure[i,j] = 0  # 柱内部
    
    # 创建图形
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # 绘制结构图
    im1 = ax1.imshow(structure, extent=[-lattice_constant/2*1e9, lattice_constant/2*1e9,
                                       -lattice_constant/2*1e9, lattice_constant/2*1e9],
                    origin='lower', cmap='gray', aspect='equal')
    ax1.set_xlabel('x (nm)', fontsize=12)
    ax1.set_ylabel('y (nm)', fontsize=12)
    ax1.set_title('光子晶体结构图\n四方点阵列 (XY面)', fontsize=14)
    
    # 添加柱的轮廓
    pillar_x = [-pillar_width/2*1e9, pillar_width/2*1e9, pillar_width/2*1e9, 
               -pillar_width/2*1e9, -pillar_width/2*1e9]
    pillar_y = [-pillar_width/2*1e9, -pillar_width/2*1e9, pillar_width/2*1e9, 
               pillar_width/2*1e9, -pillar_width/2*1e9]
    ax1.plot(pillar_x, pillar_y, 'r-', linewidth=2, label='柱边界')
    ax1.legend()
    
    # 模拟场分布
    field = np.zeros((ny, nx), dtype=complex)
    for i in range(ny):
        for j in range(nx):
            if structure[i,j] == 0:  # 柱内部
                field[i,j] = 0.1 * np.exp(1j * 2 * np.pi * (X[i,j] + Y[i,j]) / lattice_constant)
            else:  # 空气区域
                field[i,j] = np.exp(1j * 2 * np.pi * (X[i,j] + Y[i,j]) / lattice_constant)
    
    # 绘制场分布
    im2 = ax2.imshow(np.abs(field), extent=[-lattice_constant/2*1e9, lattice_constant/2*1e9,
                                           -lattice_constant/2*1e9, lattice_constant/2*1e9],
                    origin='lower', cmap='hot', aspect='equal')
    ax2.set_xlabel('x (nm)', fontsize=12)
    ax2.set_ylabel('y (nm)', fontsize=12)
    ax2.set_title('模拟场分布\n|E| (XY面)', fontsize=14)
    
    # 添加柱的轮廓
    ax2.plot(pillar_x, pillar_y, 'k-', linewidth=2, label='柱边界')
    ax2.legend()
    
    plt.tight_layout()
    plt.savefig('test_photonic_crystal_simulation.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("✓ 光子晶体结构模拟完成")

def main():
    """主函数"""
    print("基础功能测试程序")
    print("="*50)
    
    try:
        # 测试基本绘图
        test_basic_plotting()
        
        # 测试2D绘图
        test_2d_plotting()
        
        # 模拟光子晶体结构
        simulate_photonic_crystal_structure()
        
        print("\n所有测试完成！")
        print("生成的文件:")
        print("- test_basic_plotting.png")
        print("- test_2d_plotting.png") 
        print("- test_photonic_crystal_simulation.png")
        
    except Exception as e:
        print(f"测试过程中出现错误: {e}")

if __name__ == "__main__":
    main()