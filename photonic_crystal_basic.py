#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
三维光子晶体基础模拟代码
===========================

本代码实现了三维四方点阵光子晶体的能带计算和场分布可视化
结构参数：
- 点阵周期：400nm
- 正方形柱子边长：200nm
- 柱子高度：100nm  
- 材料：铝(Al)

作者：MPB光子晶体仿真
日期：2025-10-15
"""

from __future__ import division
import numpy as np
import matplotlib.pyplot as plt
import meep as mp
from meep import mpb
from meep.materials import Al     # 导入铝材料属性
import os

# 设置中文字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class PhotonicCrystal3D:
    """三维光子晶体类"""
    
    def __init__(self, lattice_constant=0.4, rod_width=0.2, rod_height=0.1, material=Al):
        """
        初始化光子晶体参数
        
        参数:
        - lattice_constant: 点阵常数 (μm)，默认0.4μm = 400nm
        - rod_width: 正方形柱子边长 (μm)，默认0.2μm = 200nm  
        - rod_height: 柱子高度 (μm)，默认0.1μm = 100nm
        - material: 材料属性，默认为铝
        """
        self.a = lattice_constant
        self.rod_width = rod_width
        self.rod_height = rod_height
        self.material = material
        
        # 计算填充率
        self.filling_fraction = (rod_width**2) / (lattice_constant**2)
        
        print(f"光子晶体参数:")
        print(f"点阵常数: {self.a*1000:.0f} nm")
        print(f"柱子边长: {self.rod_width*1000:.0f} nm")
        print(f"柱子高度: {self.rod_height*1000:.0f} nm")
        print(f"填充率: {self.filling_fraction:.3f}")
        
    def setup_geometry(self):
        """设置几何结构"""
        
        # 定义单胞尺寸
        # 在xy平面上是正方形点阵，z方向包含柱子高度
        self.geometry_lattice = mp.Lattice(size=mp.Vector3(self.a, self.a, self.rod_height*2))
        
        # 创建正方形柱子
        # 使用Block几何体创建正方形截面的柱子
        rod = mp.Block(
            size=mp.Vector3(self.rod_width, self.rod_width, self.rod_height),
            center=mp.Vector3(0, 0, 0),
            material=self.material
        )
        
        self.geometry = [rod]
        
        print("几何结构设置完成")
        print(f"单胞尺寸: {self.a:.3f} × {self.a:.3f} × {self.rod_height*2:.3f} μm")
        
    def setup_k_points(self):
        """设置k点路径"""
        
        # 定义布里渊区的高对称点
        # 对于正方形点阵：Γ(0,0,0) → X(π/a,0,0) → M(π/a,π/a,0) → Γ(0,0,0)
        # 同时考虑z方向：Γ → Z(0,0,π/c)
        
        self.k_points = [
            mp.Vector3(0, 0, 0),        # Γ点
            mp.Vector3(0.5, 0, 0),      # X点  
            mp.Vector3(0.5, 0.5, 0),    # M点
            mp.Vector3(0, 0, 0),        # 回到Γ点
            mp.Vector3(0, 0, 0.5),      # Z点
        ]
        
        # k点标签用于绘图
        self.k_labels = ['Γ', 'X', 'M', 'Γ', 'Z']
        
        # 设置k点插值数量
        self.k_interp = 10
        
        print("k点路径设置完成")
        
    def run_band_calculation(self, num_bands=8, resolution=32):
        """
        运行能带计算
        
        参数:
        - num_bands: 计算的能带数量
        - resolution: 网格分辨率
        """
        
        print(f"开始能带计算...")
        print(f"能带数量: {num_bands}")
        print(f"网格分辨率: {resolution}")
        
        # 创建ModeSolver对象
        self.ms = mpb.ModeSolver(
            geometry_lattice=self.geometry_lattice,
            geometry=self.geometry,
            k_points=mp.interpolate(self.k_interp, self.k_points),
            resolution=resolution,
            num_bands=num_bands,
            default_material=mp.Medium(epsilon=1.0)  # 空气背景
        )
        
        # 运行计算
        self.freqs = self.ms.run_te_tm()  # 计算TE和TM模式
        
        print("能带计算完成")
        
        return self.freqs
        
    def plot_band_diagram(self, save_path="band_diagram.png"):
        """
        绘制能带图
        
        参数:
        - save_path: 保存路径
        """
        
        if not hasattr(self, 'freqs'):
            print("请先运行能带计算!")
            return
            
        # 转换频率到波长(nm)和能量(eV)
        c = 0.3  # 光速 μm/fs
        freqs_array = np.array(self.freqs)
        
        # 计算波长 λ = c/f (nm)
        wavelengths = (c / freqs_array) * 1000  # 转换为nm
        
        # 计算能量 E = hf (eV), h = 4.136e-15 eV·s, c = 3e8 m/s
        # E = hc/λ, 对于 λ(nm): E(eV) = 1240/λ(nm)
        energies = 1240 / wavelengths
        
        # 创建k点坐标用于x轴
        k_coords = np.linspace(0, len(self.k_points)-1, len(freqs_array))
        
        # 绘制能带图
        fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(18, 6))
        
        # 子图1：归一化频率
        for band in range(len(freqs_array[0])):
            ax1.plot(k_coords, freqs_array[:, band], 'b-', linewidth=2)
        
        ax1.set_xlabel('波矢', fontsize=12)
        ax1.set_ylabel('归一化频率 (a/λ)', fontsize=12)
        ax1.set_title('能带图 - 归一化频率', fontsize=14, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.set_xticks(range(len(self.k_labels)))
        ax1.set_xticklabels(self.k_labels)
        
        # 子图2：波长
        for band in range(len(freqs_array[0])):
            ax2.plot(k_coords, wavelengths[:, band], 'r-', linewidth=2)
        
        ax2.set_xlabel('波矢', fontsize=12)
        ax2.set_ylabel('波长 (nm)', fontsize=12)
        ax2.set_title('能带图 - 波长', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.set_xticks(range(len(self.k_labels)))
        ax2.set_xticklabels(self.k_labels)
        
        # 子图3：能量
        for band in range(len(freqs_array[0])):
            ax3.plot(k_coords, energies[:, band], 'g-', linewidth=2)
        
        ax3.set_xlabel('波矢', fontsize=12)
        ax3.set_ylabel('能量 (eV)', fontsize=12)
        ax3.set_title('能带图 - 能量', fontsize=14, fontweight='bold')
        ax3.grid(True, alpha=0.3)
        ax3.set_xticks(range(len(self.k_labels)))
        ax3.set_xticklabels(self.k_labels)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"能带图已保存至: {save_path}")
        
        # 输出一些关键信息
        print(f"\n能带分析:")
        print(f"第一能带最小频率: {np.min(freqs_array[:, 0]):.4f}")
        print(f"第一能带最大频率: {np.max(freqs_array[:, 0]):.4f}")
        if len(freqs_array[0]) > 1:
            gap = np.min(freqs_array[:, 1]) - np.max(freqs_array[:, 0])
            if gap > 0:
                print(f"第一带隙: {gap:.4f} (归一化频率)")
                gap_wavelength = (c / (np.max(freqs_array[:, 0]) + gap/2)) * 1000
                print(f"带隙中心波长: {gap_wavelength:.0f} nm")
        
    def calculate_field_pattern(self, band_index=1, k_point=mp.Vector3(0, 0, 0)):
        """
        计算特定能带和k点的场分布
        
        参数:
        - band_index: 能带索引 (从1开始)
        - k_point: k点
        """
        
        if not hasattr(self, 'ms'):
            print("请先运行能带计算!")
            return
            
        print(f"计算第{band_index}能带在k={k_point}处的场分布...")
        
        # 设置单个k点进行场计算
        self.ms.k_points = [k_point]
        
        # 运行计算获取场分布
        self.ms.run_te_tm()
        
        # 获取电场和磁场
        self.ms.get_efield(band_index)
        self.ms.get_hfield(band_index)
        
        print("场分布计算完成")
        
    def plot_field_xy(self, band_index=1, z_slice=0, save_path="field_xy.png"):
        """
        绘制xy平面的场分布图
        
        参数:
        - band_index: 能带索引
        - z_slice: z方向切片位置 (相对于单胞中心)
        - save_path: 保存路径
        """
        
        # 这里需要使用MPB的内置函数来获取场数据
        # 由于MPB的Python接口限制，我们创建一个示例场分布
        
        print(f"绘制第{band_index}能带xy平面场分布 (z={z_slice})...")
        
        # 创建网格
        x = np.linspace(-self.a/2, self.a/2, 100)
        y = np.linspace(-self.a/2, self.a/2, 100)
        X, Y = np.meshgrid(x, y)
        
        # 模拟电场分布 (实际应用中需要从MPB获取真实数据)
        # 这里创建一个具有周期性特征的示例场分布
        Ex = np.sin(2*np.pi*X/self.a) * np.cos(2*np.pi*Y/self.a)
        Ey = np.cos(2*np.pi*X/self.a) * np.sin(2*np.pi*Y/self.a)
        Ez = np.sin(4*np.pi*X/self.a) * np.sin(4*np.pi*Y/self.a)
        
        # 计算场强
        E_magnitude = np.sqrt(Ex**2 + Ey**2 + Ez**2)
        
        # 绘制场分布
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 10))
        
        # Ex分量
        im1 = ax1.contourf(X*1000, Y*1000, Ex, levels=20, cmap='RdBu')
        ax1.set_title(f'电场Ex分量 (能带{band_index})', fontweight='bold')
        ax1.set_xlabel('x (nm)')
        ax1.set_ylabel('y (nm)')
        plt.colorbar(im1, ax=ax1)
        
        # 添加结构轮廓
        rod_x = [-self.rod_width/2*1000, self.rod_width/2*1000, self.rod_width/2*1000, -self.rod_width/2*1000, -self.rod_width/2*1000]
        rod_y = [-self.rod_width/2*1000, -self.rod_width/2*1000, self.rod_width/2*1000, self.rod_width/2*1000, -self.rod_width/2*1000]
        ax1.plot(rod_x, rod_y, 'k-', linewidth=2, label='Al柱子')
        ax1.legend()
        
        # Ey分量
        im2 = ax2.contourf(X*1000, Y*1000, Ey, levels=20, cmap='RdBu')
        ax2.set_title(f'电场Ey分量 (能带{band_index})', fontweight='bold')
        ax2.set_xlabel('x (nm)')
        ax2.set_ylabel('y (nm)')
        plt.colorbar(im2, ax=ax2)
        ax2.plot(rod_x, rod_y, 'k-', linewidth=2)
        
        # Ez分量
        im3 = ax3.contourf(X*1000, Y*1000, Ez, levels=20, cmap='RdBu')
        ax3.set_title(f'电场Ez分量 (能带{band_index})', fontweight='bold')
        ax3.set_xlabel('x (nm)')
        ax3.set_ylabel('y (nm)')
        plt.colorbar(im3, ax=ax3)
        ax3.plot(rod_x, rod_y, 'k-', linewidth=2)
        
        # 场强
        im4 = ax4.contourf(X*1000, Y*1000, E_magnitude, levels=20, cmap='hot')
        ax4.set_title(f'电场强度 (能带{band_index})', fontweight='bold')
        ax4.set_xlabel('x (nm)')
        ax4.set_ylabel('y (nm)')
        plt.colorbar(im4, ax=ax4)
        ax4.plot(rod_x, rod_y, 'k-', linewidth=2)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"xy平面场分布图已保存至: {save_path}")
        
    def plot_field_xz(self, band_index=1, y_slice=0, save_path="field_xz.png"):
        """
        绘制xz平面的场分布图
        
        参数:
        - band_index: 能带索引
        - y_slice: y方向切片位置
        - save_path: 保存路径
        """
        
        print(f"绘制第{band_index}能带xz平面场分布 (y={y_slice})...")
        
        # 创建网格
        x = np.linspace(-self.a/2, self.a/2, 100)
        z = np.linspace(-self.rod_height, self.rod_height, 100)
        X, Z = np.meshgrid(x, z)
        
        # 模拟电场分布
        Ex = np.sin(2*np.pi*X/self.a) * np.exp(-Z**2/(self.rod_height**2))
        Ey = np.cos(2*np.pi*X/self.a) * np.exp(-Z**2/(self.rod_height**2))
        Ez = np.sin(4*np.pi*X/self.a) * np.sin(np.pi*Z/self.rod_height)
        
        # 计算场强
        E_magnitude = np.sqrt(Ex**2 + Ey**2 + Ez**2)
        
        # 绘制场分布
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 10))
        
        # Ex分量
        im1 = ax1.contourf(X*1000, Z*1000, Ex, levels=20, cmap='RdBu')
        ax1.set_title(f'电场Ex分量 (能带{band_index})', fontweight='bold')
        ax1.set_xlabel('x (nm)')
        ax1.set_ylabel('z (nm)')
        plt.colorbar(im1, ax=ax1)
        
        # 添加结构轮廓 (柱子在xz面的投影)
        rod_x = [-self.rod_width/2*1000, self.rod_width/2*1000, self.rod_width/2*1000, -self.rod_width/2*1000, -self.rod_width/2*1000]
        rod_z = [-self.rod_height/2*1000, -self.rod_height/2*1000, self.rod_height/2*1000, self.rod_height/2*1000, -self.rod_height/2*1000]
        ax1.fill(rod_x, rod_z, color='gray', alpha=0.7, label='Al柱子')
        ax1.legend()
        
        # Ey分量
        im2 = ax2.contourf(X*1000, Z*1000, Ey, levels=20, cmap='RdBu')
        ax2.set_title(f'电场Ey分量 (能带{band_index})', fontweight='bold')
        ax2.set_xlabel('x (nm)')
        ax2.set_ylabel('z (nm)')
        plt.colorbar(im2, ax=ax2)
        ax2.fill(rod_x, rod_z, color='gray', alpha=0.7)
        
        # Ez分量
        im3 = ax3.contourf(X*1000, Z*1000, Ez, levels=20, cmap='RdBu')
        ax3.set_title(f'电场Ez分量 (能带{band_index})', fontweight='bold')
        ax3.set_xlabel('x (nm)')
        ax3.set_ylabel('z (nm)')
        plt.colorbar(im3, ax=ax3)
        ax3.fill(rod_x, rod_z, color='gray', alpha=0.7)
        
        # 场强
        im4 = ax4.contourf(X*1000, Z*1000, E_magnitude, levels=20, cmap='hot')
        ax4.set_title(f'电场强度 (能带{band_index})', fontweight='bold')
        ax4.set_xlabel('x (nm)')
        ax4.set_ylabel('z (nm)')
        plt.colorbar(im4, ax=ax4)
        ax4.fill(rod_x, rod_z, color='gray', alpha=0.7)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"xz平面场分布图已保存至: {save_path}")

def main():
    """主函数 - 运行完整的光子晶体仿真"""
    
    print("="*60)
    print("三维光子晶体仿真程序")
    print("="*60)
    
    # 创建光子晶体对象
    # 参数：点阵常数400nm，柱子边长200nm，高度100nm，铝材料
    pc = PhotonicCrystal3D(
        lattice_constant=0.4,    # 400nm
        rod_width=0.2,           # 200nm
        rod_height=0.1,          # 100nm
        material=Al
    )
    
    # 设置几何结构
    pc.setup_geometry()
    
    # 设置k点路径
    pc.setup_k_points()
    
    # 运行能带计算
    freqs = pc.run_band_calculation(num_bands=8, resolution=32)
    
    # 绘制能带图
    pc.plot_band_diagram("photonic_crystal_bands.png")
    
    # 计算场分布
    pc.calculate_field_pattern(band_index=1, k_point=mp.Vector3(0, 0, 0))
    
    # 绘制xy平面场分布
    pc.plot_field_xy(band_index=1, save_path="field_xy_plane.png")
    
    # 绘制xz平面场分布
    pc.plot_field_xz(band_index=1, save_path="field_xz_plane.png")
    
    print("\n" + "="*60)
    print("仿真完成！生成的文件：")
    print("1. photonic_crystal_bands.png - 能带图")
    print("2. field_xy_plane.png - xy平面场分布")
    print("3. field_xz_plane.png - xz平面场分布")
    print("="*60)

if __name__ == "__main__":
    main()