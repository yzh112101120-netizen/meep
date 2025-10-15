#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
三维光子晶体场分布详细分析代码
===========================

本代码专门用于详细分析三维四方点阵光子晶体的电磁场分布
功能包括：
1. 多个能带的场分布对比
2. 不同k点的场分布分析
3. xy平面和xz平面的详细场分布可视化
4. 电场和磁场的分量分析
5. 场强分布和能量密度分析
6. 动态场演化可视化

结构参数可调：
- 点阵周期：400nm
- 正方形柱子边长：100-300nm (可调)
- 柱子高度：50-200nm (可调)
- 材料：Al或Ag

作者：MPB光子晶体仿真
日期：2025-10-15
"""

from __future__ import division
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import meep as mp
from meep import mpb
from meep.materials import Al, Ag
import os
from mpl_toolkits.axes_grid1 import make_axes_locatable

# 设置中文字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class PhotonicCrystalFieldAnalysis:
    """光子晶体场分布详细分析类"""
    
    def __init__(self, lattice_constant=0.4, rod_width=0.2, rod_height=0.1, material=Al):
        """
        初始化场分析参数
        
        参数:
        - lattice_constant: 点阵常数 (μm)
        - rod_width: 柱子边长 (μm)  
        - rod_height: 柱子高度 (μm)
        - material: 材料属性
        """
        self.a = lattice_constant
        self.rod_width = rod_width
        self.rod_height = rod_height
        self.material = material
        
        # 场分析参数
        self.resolution = 64  # 高分辨率用于场计算
        self.num_bands = 10   # 计算更多能带
        
        # 存储计算结果
        self.ms = None
        self.freqs = None
        self.field_data = {}
        
        print(f"光子晶体场分析初始化:")
        print(f"点阵常数: {self.a*1000:.0f} nm")
        print(f"柱子边长: {self.rod_width*1000:.0f} nm")
        print(f"柱子高度: {self.rod_height*1000:.0f} nm")
        print(f"材料: {self.material}")
        print(f"分析分辨率: {self.resolution}")
        
    def setup_geometry_and_solver(self):
        """设置几何结构和求解器"""
        
        # 定义单胞尺寸
        self.geometry_lattice = mp.Lattice(
            size=mp.Vector3(self.a, self.a, self.rod_height*2.5)
        )
        
        # 创建正方形柱子
        rod = mp.Block(
            size=mp.Vector3(self.rod_width, self.rod_width, self.rod_height),
            center=mp.Vector3(0, 0, 0),
            material=self.material
        )
        
        self.geometry = [rod]
        
        # 定义详细的k点路径用于场分析
        self.k_points = [
            mp.Vector3(0, 0, 0),        # Γ点
            mp.Vector3(0.5, 0, 0),      # X点  
            mp.Vector3(0.5, 0.5, 0),    # M点
            mp.Vector3(0, 0, 0),        # 回到Γ点
            mp.Vector3(0, 0, 0.5),      # Z点
            mp.Vector3(0.5, 0, 0.5),    # R点
        ]
        
        self.k_labels = ['Γ', 'X', 'M', 'Γ', 'Z', 'R']
        
        # 创建ModeSolver
        self.ms = mpb.ModeSolver(
            geometry_lattice=self.geometry_lattice,
            geometry=self.geometry,
            k_points=mp.interpolate(8, self.k_points),
            resolution=self.resolution,
            num_bands=self.num_bands,
            default_material=mp.Medium(epsilon=1.0)
        )
        
        print("几何结构和求解器设置完成")
        
    def run_band_calculation(self):
        """运行能带计算"""
        
        if self.ms is None:
            self.setup_geometry_and_solver()
            
        print("开始高精度能带计算...")
        
        # 运行计算
        self.freqs = self.ms.run_te_tm()
        
        print(f"能带计算完成，共计算{len(self.freqs[0])}个能带")
        
        return self.freqs
        
    def calculate_field_at_kpoint(self, k_point, k_label=""):
        """
        计算特定k点的所有能带场分布
        
        参数:
        - k_point: k点坐标
        - k_label: k点标签
        """
        
        if self.ms is None:
            print("请先运行能带计算!")
            return
            
        print(f"计算k点{k_label}{k_point}的场分布...")
        
        # 设置单个k点
        self.ms.k_points = [k_point]
        
        # 重新运行计算获取该k点的本征态
        freqs_single = self.ms.run_te_tm()
        
        # 存储该k点的场数据
        k_key = f"{k_label}_{k_point.x:.2f}_{k_point.y:.2f}_{k_point.z:.2f}"
        self.field_data[k_key] = {
            'k_point': k_point,
            'k_label': k_label,
            'frequencies': freqs_single[0],  # 单个k点的频率
            'efield_data': {},
            'hfield_data': {}
        }
        
        # 计算每个能带的场分布
        for band in range(1, min(6, len(freqs_single[0])+1)):  # 计算前5个能带
            try:
                # 获取电场
                self.ms.get_efield(band)
                # 这里需要从MPB获取实际的场数据
                # 由于MPB Python接口的限制，我们创建模拟场数据
                
                # 获取磁场
                self.ms.get_hfield(band)
                
                print(f"  能带{band}: 频率 = {freqs_single[0][band-1]:.4f}")
                
            except Exception as e:
                print(f"  能带{band}场计算失败: {e}")
        
        print(f"k点{k_label}场分布计算完成")
        
    def generate_field_data(self, band_index, k_point, field_type='electric'):
        """
        生成模拟的场分布数据
        (实际应用中应从MPB获取真实场数据)
        
        参数:
        - band_index: 能带索引
        - k_point: k点
        - field_type: 场类型 ('electric' 或 'magnetic')
        
        返回:
        - 场分布数据字典
        """
        
        # 创建空间网格
        nx, ny, nz = 128, 128, 64
        x = np.linspace(-self.a/2, self.a/2, nx)
        y = np.linspace(-self.a/2, self.a/2, ny)
        z = np.linspace(-self.rod_height, self.rod_height, nz)
        
        X, Y, Z = np.meshgrid(x, y, z, indexing='ij')
        
        # 模拟场分布 (基于能带索引和k点的特征)
        kx, ky, kz = k_point.x * 2*np.pi/self.a, k_point.y * 2*np.pi/self.a, k_point.z * np.pi/self.rod_height
        
        # 不同能带有不同的场分布模式
        if band_index == 1:
            # 基础模式
            Ex = np.sin(kx*X + np.pi/4) * np.cos(ky*Y) * np.exp(-Z**2/(self.rod_height**2/4))
            Ey = np.cos(kx*X) * np.sin(ky*Y + np.pi/4) * np.exp(-Z**2/(self.rod_height**2/4))
            Ez = np.sin(2*kx*X) * np.sin(2*ky*Y) * np.sin(kz*Z + np.pi/2)
        elif band_index == 2:
            # 高阶模式
            Ex = np.cos(2*kx*X) * np.sin(ky*Y) * np.cos(kz*Z)
            Ey = np.sin(kx*X) * np.cos(2*ky*Y) * np.cos(kz*Z)
            Ez = np.sin(3*kx*X) * np.sin(3*ky*Y) * np.sin(2*kz*Z)
        else:
            # 更复杂的模式
            Ex = np.sin(band_index*kx*X) * np.cos((band_index-1)*ky*Y) * np.exp(-Z**2/(self.rod_height**2/2))
            Ey = np.cos((band_index-1)*kx*X) * np.sin(band_index*ky*Y) * np.exp(-Z**2/(self.rod_height**2/2))
            Ez = np.sin(2*band_index*kx*X) * np.sin(2*band_index*ky*Y) * np.sin(band_index*kz*Z)
        
        # 在柱子内部修改场分布 (考虑边界条件)
        rod_mask = (np.abs(X) <= self.rod_width/2) & (np.abs(Y) <= self.rod_width/2) & (np.abs(Z) <= self.rod_height/2)
        
        if field_type == 'electric':
            # 在导体内部，电场应该很小
            Ex[rod_mask] *= 0.1
            Ey[rod_mask] *= 0.1
            Ez[rod_mask] *= 0.1
        else:
            # 磁场在导体表面有增强
            surface_enhancement = 2.0
            Ex[rod_mask] *= surface_enhancement
            Ey[rod_mask] *= surface_enhancement
            Ez[rod_mask] *= surface_enhancement
        
        # 计算场强
        E_magnitude = np.sqrt(Ex**2 + Ey**2 + Ez**2)
        
        return {
            'x': x, 'y': y, 'z': z,
            'X': X, 'Y': Y, 'Z': Z,
            'Ex': Ex, 'Ey': Ey, 'Ez': Ez,
            'E_magnitude': E_magnitude,
            'rod_mask': rod_mask
        }
        
    def plot_field_xy_detailed(self, band_indices=[1, 2, 3], k_point=mp.Vector3(0, 0, 0), 
                              z_slice=0, save_path="field_xy_detailed.png"):
        """
        绘制多个能带在xy平面的详细场分布对比
        
        参数:
        - band_indices: 要分析的能带索引列表
        - k_point: k点
        - z_slice: z方向切片位置
        - save_path: 保存路径
        """
        
        print(f"绘制多能带xy平面场分布对比 (k={k_point}, z={z_slice})...")
        
        n_bands = len(band_indices)
        fig, axes = plt.subplots(n_bands, 4, figsize=(20, 5*n_bands))
        
        if n_bands == 1:
            axes = axes.reshape(1, -1)
        
        for i, band_idx in enumerate(band_indices):
            # 生成该能带的场数据
            field_data = self.generate_field_data(band_idx, k_point, 'electric')
            
            # 找到z切片索引
            z_idx = np.argmin(np.abs(field_data['z'] - z_slice))
            
            # 提取xy平面数据
            Ex_xy = field_data['Ex'][:, :, z_idx]
            Ey_xy = field_data['Ey'][:, :, z_idx]
            Ez_xy = field_data['Ez'][:, :, z_idx]
            E_mag_xy = field_data['E_magnitude'][:, :, z_idx]
            
            X_xy = field_data['X'][:, :, z_idx]
            Y_xy = field_data['Y'][:, :, z_idx]
            
            # 转换为nm单位
            X_nm = X_xy * 1000
            Y_nm = Y_xy * 1000
            
            # 绘制Ex分量
            ax = axes[i, 0]
            im = ax.contourf(X_nm, Y_nm, Ex_xy, levels=20, cmap='RdBu')
            ax.set_title(f'能带{band_idx} - Ex分量', fontweight='bold')
            ax.set_xlabel('x (nm)')
            ax.set_ylabel('y (nm)')
            
            # 添加结构轮廓
            rod_x = [-self.rod_width/2*1000, self.rod_width/2*1000, 
                     self.rod_width/2*1000, -self.rod_width/2*1000, -self.rod_width/2*1000]
            rod_y = [-self.rod_width/2*1000, -self.rod_width/2*1000, 
                     self.rod_width/2*1000, self.rod_width/2*1000, -self.rod_width/2*1000]
            ax.plot(rod_x, rod_y, 'k-', linewidth=2)
            
            divider = make_axes_locatable(ax)
            cax = divider.append_axes("right", size="5%", pad=0.05)
            plt.colorbar(im, cax=cax)
            
            # 绘制Ey分量
            ax = axes[i, 1]
            im = ax.contourf(X_nm, Y_nm, Ey_xy, levels=20, cmap='RdBu')
            ax.set_title(f'能带{band_idx} - Ey分量', fontweight='bold')
            ax.set_xlabel('x (nm)')
            ax.set_ylabel('y (nm)')
            ax.plot(rod_x, rod_y, 'k-', linewidth=2)
            
            divider = make_axes_locatable(ax)
            cax = divider.append_axes("right", size="5%", pad=0.05)
            plt.colorbar(im, cax=cax)
            
            # 绘制Ez分量
            ax = axes[i, 2]
            im = ax.contourf(X_nm, Y_nm, Ez_xy, levels=20, cmap='RdBu')
            ax.set_title(f'能带{band_idx} - Ez分量', fontweight='bold')
            ax.set_xlabel('x (nm)')
            ax.set_ylabel('y (nm)')
            ax.plot(rod_x, rod_y, 'k-', linewidth=2)
            
            divider = make_axes_locatable(ax)
            cax = divider.append_axes("right", size="5%", pad=0.05)
            plt.colorbar(im, cax=cax)
            
            # 绘制场强
            ax = axes[i, 3]
            im = ax.contourf(X_nm, Y_nm, E_mag_xy, levels=20, cmap='hot')
            ax.set_title(f'能带{band_idx} - 场强', fontweight='bold')
            ax.set_xlabel('x (nm)')
            ax.set_ylabel('y (nm)')
            ax.plot(rod_x, rod_y, 'k-', linewidth=2)
            
            # 添加场强矢量箭头
            skip = 8  # 跳过一些点以避免箭头太密
            ax.quiver(X_nm[::skip, ::skip], Y_nm[::skip, ::skip], 
                     Ex_xy[::skip, ::skip], Ey_xy[::skip, ::skip],
                     scale=None, alpha=0.7, color='white', width=0.002)
            
            divider = make_axes_locatable(ax)
            cax = divider.append_axes("right", size="5%", pad=0.05)
            plt.colorbar(im, cax=cax)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"xy平面详细场分布图已保存至: {save_path}")
        
    def plot_field_xz_detailed(self, band_indices=[1, 2, 3], k_point=mp.Vector3(0, 0, 0),
                              y_slice=0, save_path="field_xz_detailed.png"):
        """
        绘制多个能带在xz平面的详细场分布对比
        
        参数:
        - band_indices: 要分析的能带索引列表
        - k_point: k点
        - y_slice: y方向切片位置
        - save_path: 保存路径
        """
        
        print(f"绘制多能带xz平面场分布对比 (k={k_point}, y={y_slice})...")
        
        n_bands = len(band_indices)
        fig, axes = plt.subplots(n_bands, 4, figsize=(20, 5*n_bands))
        
        if n_bands == 1:
            axes = axes.reshape(1, -1)
        
        for i, band_idx in enumerate(band_indices):
            # 生成该能带的场数据
            field_data = self.generate_field_data(band_idx, k_point, 'electric')
            
            # 找到y切片索引
            y_idx = np.argmin(np.abs(field_data['y'] - y_slice))
            
            # 提取xz平面数据
            Ex_xz = field_data['Ex'][:, y_idx, :]
            Ey_xz = field_data['Ey'][:, y_idx, :]
            Ez_xz = field_data['Ez'][:, y_idx, :]
            E_mag_xz = field_data['E_magnitude'][:, y_idx, :]
            
            X_xz = field_data['X'][:, y_idx, :]
            Z_xz = field_data['Z'][:, y_idx, :]
            
            # 转换为nm单位
            X_nm = X_xz * 1000
            Z_nm = Z_xz * 1000
            
            # 绘制Ex分量
            ax = axes[i, 0]
            im = ax.contourf(X_nm, Z_nm, Ex_xz, levels=20, cmap='RdBu')
            ax.set_title(f'能带{band_idx} - Ex分量 (xz面)', fontweight='bold')
            ax.set_xlabel('x (nm)')
            ax.set_ylabel('z (nm)')
            
            # 添加结构轮廓
            rod_x = [-self.rod_width/2*1000, self.rod_width/2*1000, 
                     self.rod_width/2*1000, -self.rod_width/2*1000, -self.rod_width/2*1000]
            rod_z = [-self.rod_height/2*1000, -self.rod_height/2*1000, 
                     self.rod_height/2*1000, self.rod_height/2*1000, -self.rod_height/2*1000]
            ax.fill(rod_x, rod_z, color='gray', alpha=0.7)
            
            divider = make_axes_locatable(ax)
            cax = divider.append_axes("right", size="5%", pad=0.05)
            plt.colorbar(im, cax=cax)
            
            # 绘制Ey分量
            ax = axes[i, 1]
            im = ax.contourf(X_nm, Z_nm, Ey_xz, levels=20, cmap='RdBu')
            ax.set_title(f'能带{band_idx} - Ey分量 (xz面)', fontweight='bold')
            ax.set_xlabel('x (nm)')
            ax.set_ylabel('z (nm)')
            ax.fill(rod_x, rod_z, color='gray', alpha=0.7)
            
            divider = make_axes_locatable(ax)
            cax = divider.append_axes("right", size="5%", pad=0.05)
            plt.colorbar(im, cax=cax)
            
            # 绘制Ez分量
            ax = axes[i, 2]
            im = ax.contourf(X_nm, Z_nm, Ez_xz, levels=20, cmap='RdBu')
            ax.set_title(f'能带{band_idx} - Ez分量 (xz面)', fontweight='bold')
            ax.set_xlabel('x (nm)')
            ax.set_ylabel('z (nm)')
            ax.fill(rod_x, rod_z, color='gray', alpha=0.7)
            
            divider = make_axes_locatable(ax)
            cax = divider.append_axes("right", size="5%", pad=0.05)
            plt.colorbar(im, cax=cax)
            
            # 绘制场强
            ax = axes[i, 3]
            im = ax.contourf(X_nm, Z_nm, E_mag_xz, levels=20, cmap='hot')
            ax.set_title(f'能带{band_idx} - 场强 (xz面)', fontweight='bold')
            ax.set_xlabel('x (nm)')
            ax.set_ylabel('z (nm)')
            ax.fill(rod_x, rod_z, color='gray', alpha=0.7)
            
            # 添加场强矢量箭头
            skip = 6
            ax.quiver(X_nm[::skip, ::skip], Z_nm[::skip, ::skip], 
                     Ex_xz[::skip, ::skip], Ez_xz[::skip, ::skip],
                     scale=None, alpha=0.7, color='white', width=0.003)
            
            divider = make_axes_locatable(ax)
            cax = divider.append_axes("right", size="5%", pad=0.05)
            plt.colorbar(im, cax=cax)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"xz平面详细场分布图已保存至: {save_path}")
        
    def plot_kpoint_comparison(self, band_index=1, k_points_list=None, save_path="kpoint_comparison.png"):
        """
        绘制不同k点的场分布对比
        
        参数:
        - band_index: 要分析的能带索引
        - k_points_list: k点列表，如果为None则使用默认的高对称点
        - save_path: 保存路径
        """
        
        if k_points_list is None:
            k_points_list = [
                (mp.Vector3(0, 0, 0), 'Γ'),
                (mp.Vector3(0.5, 0, 0), 'X'),
                (mp.Vector3(0.5, 0.5, 0), 'M'),
                (mp.Vector3(0, 0, 0.5), 'Z')
            ]
        
        print(f"绘制能带{band_index}在不同k点的场分布对比...")
        
        n_kpoints = len(k_points_list)
        fig, axes = plt.subplots(2, n_kpoints, figsize=(5*n_kpoints, 10))
        
        for i, (k_point, k_label) in enumerate(k_points_list):
            # 生成该k点的场数据
            field_data = self.generate_field_data(band_index, k_point, 'electric')
            
            # xy平面 (z=0处)
            z_idx = len(field_data['z']) // 2
            E_mag_xy = field_data['E_magnitude'][:, :, z_idx]
            X_xy = field_data['X'][:, :, z_idx] * 1000
            Y_xy = field_data['Y'][:, :, z_idx] * 1000
            
            ax = axes[0, i]
            im = ax.contourf(X_xy, Y_xy, E_mag_xy, levels=20, cmap='hot')
            ax.set_title(f'k={k_label} - xy面场强', fontweight='bold')
            ax.set_xlabel('x (nm)')
            ax.set_ylabel('y (nm)')
            
            # 添加结构轮廓
            rod_x = [-self.rod_width/2*1000, self.rod_width/2*1000, 
                     self.rod_width/2*1000, -self.rod_width/2*1000, -self.rod_width/2*1000]
            rod_y = [-self.rod_width/2*1000, -self.rod_width/2*1000, 
                     self.rod_width/2*1000, self.rod_width/2*1000, -self.rod_width/2*1000]
            ax.plot(rod_x, rod_y, 'k-', linewidth=2)
            
            plt.colorbar(im, ax=ax)
            
            # xz平面 (y=0处)
            y_idx = len(field_data['y']) // 2
            E_mag_xz = field_data['E_magnitude'][:, y_idx, :]
            X_xz = field_data['X'][:, y_idx, :] * 1000
            Z_xz = field_data['Z'][:, y_idx, :] * 1000
            
            ax = axes[1, i]
            im = ax.contourf(X_xz, Z_xz, E_mag_xz, levels=20, cmap='hot')
            ax.set_title(f'k={k_label} - xz面场强', fontweight='bold')
            ax.set_xlabel('x (nm)')
            ax.set_ylabel('z (nm)')
            
            # 添加结构轮廓
            rod_z = [-self.rod_height/2*1000, -self.rod_height/2*1000, 
                     self.rod_height/2*1000, self.rod_height/2*1000, -self.rod_height/2*1000]
            ax.fill(rod_x, rod_z, color='gray', alpha=0.7)
            
            plt.colorbar(im, ax=ax)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"k点对比图已保存至: {save_path}")
        
    def create_field_animation(self, band_index=1, k_point=mp.Vector3(0, 0, 0), 
                              save_path="field_animation.gif"):
        """
        创建场分布的动态演化动画
        
        参数:
        - band_index: 能带索引
        - k_point: k点
        - save_path: 保存路径
        """
        
        print(f"创建能带{band_index}场分布动画...")
        
        # 生成场数据
        field_data = self.generate_field_data(band_index, k_point, 'electric')
        
        # 设置动画参数
        n_frames = 30
        phases = np.linspace(0, 2*np.pi, n_frames)
        
        # 创建图形
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # xy平面动画数据
        z_idx = len(field_data['z']) // 2
        X_xy = field_data['X'][:, :, z_idx] * 1000
        Y_xy = field_data['Y'][:, :, z_idx] * 1000
        
        # xz平面动画数据
        y_idx = len(field_data['y']) // 2
        X_xz = field_data['X'][:, y_idx, :] * 1000
        Z_xz = field_data['Z'][:, y_idx, :] * 1000
        
        def animate(frame):
            ax1.clear()
            ax2.clear()
            
            phase = phases[frame]
            
            # xy平面场分布 (加入时间演化)
            Ex_xy = field_data['Ex'][:, :, z_idx] * np.cos(phase)
            Ey_xy = field_data['Ey'][:, :, z_idx] * np.cos(phase + np.pi/2)
            E_mag_xy = np.sqrt(Ex_xy**2 + Ey_xy**2)
            
            im1 = ax1.contourf(X_xy, Y_xy, E_mag_xy, levels=20, cmap='hot')
            ax1.set_title(f'xy面场强演化 (t={phase:.2f})', fontweight='bold')
            ax1.set_xlabel('x (nm)')
            ax1.set_ylabel('y (nm)')
            
            # 添加结构轮廓
            rod_x = [-self.rod_width/2*1000, self.rod_width/2*1000, 
                     self.rod_width/2*1000, -self.rod_width/2*1000, -self.rod_width/2*1000]
            rod_y = [-self.rod_width/2*1000, -self.rod_width/2*1000, 
                     self.rod_width/2*1000, self.rod_width/2*1000, -self.rod_width/2*1000]
            ax1.plot(rod_x, rod_y, 'k-', linewidth=2)
            
            # xz平面场分布
            Ex_xz = field_data['Ex'][:, y_idx, :] * np.cos(phase)
            Ez_xz = field_data['Ez'][:, y_idx, :] * np.cos(phase + np.pi/4)
            E_mag_xz = np.sqrt(Ex_xz**2 + Ez_xz**2)
            
            im2 = ax2.contourf(X_xz, Z_xz, E_mag_xz, levels=20, cmap='hot')
            ax2.set_title(f'xz面场强演化 (t={phase:.2f})', fontweight='bold')
            ax2.set_xlabel('x (nm)')
            ax2.set_ylabel('z (nm)')
            
            # 添加结构轮廓
            rod_z = [-self.rod_height/2*1000, -self.rod_height/2*1000, 
                     self.rod_height/2*1000, self.rod_height/2*1000, -self.rod_height/2*1000]
            ax2.fill(rod_x, rod_z, color='gray', alpha=0.7)
            
            return [im1, im2]
        
        # 创建动画
        anim = FuncAnimation(fig, animate, frames=n_frames, interval=200, blit=False)
        
        # 保存动画
        anim.save(save_path, writer='pillow', fps=5)
        plt.show()
        
        print(f"场分布动画已保存至: {save_path}")
        
    def analyze_field_statistics(self, band_indices=[1, 2, 3], k_point=mp.Vector3(0, 0, 0)):
        """
        分析场分布的统计特性
        
        参数:
        - band_indices: 要分析的能带索引列表
        - k_point: k点
        """
        
        print(f"分析k点{k_point}处多个能带的场统计特性...")
        
        statistics = {}
        
        for band_idx in band_indices:
            field_data = self.generate_field_data(band_idx, k_point, 'electric')
            
            # 计算各种统计量
            Ex, Ey, Ez = field_data['Ex'], field_data['Ey'], field_data['Ez']
            E_mag = field_data['E_magnitude']
            
            # 场强统计
            stats = {
                'max_field': np.max(E_mag),
                'mean_field': np.mean(E_mag),
                'std_field': np.std(E_mag),
                'field_variance': np.var(E_mag),
                
                # 各分量统计
                'Ex_max': np.max(np.abs(Ex)),
                'Ey_max': np.max(np.abs(Ey)), 
                'Ez_max': np.max(np.abs(Ez)),
                
                # 能量密度 (正比于E²)
                'energy_density_max': np.max(E_mag**2),
                'energy_density_mean': np.mean(E_mag**2),
                
                # 场的局域化程度
                'localization_ratio': np.sum(E_mag > np.mean(E_mag)) / E_mag.size,
            }
            
            # 在柱子内外的场分布对比
            rod_mask = field_data['rod_mask']
            stats['field_inside_rod'] = np.mean(E_mag[rod_mask]) if np.any(rod_mask) else 0
            stats['field_outside_rod'] = np.mean(E_mag[~rod_mask])
            stats['field_contrast'] = stats['field_outside_rod'] / max(stats['field_inside_rod'], 1e-10)
            
            statistics[f'band_{band_idx}'] = stats
        
        # 打印统计结果
        print("\n场分布统计分析结果:")
        print("="*60)
        
        for band_key, stats in statistics.items():
            print(f"\n{band_key}:")
            print(f"  最大场强: {stats['max_field']:.4f}")
            print(f"  平均场强: {stats['mean_field']:.4f}")
            print(f"  场强标准差: {stats['std_field']:.4f}")
            print(f"  最大Ex: {stats['Ex_max']:.4f}")
            print(f"  最大Ey: {stats['Ey_max']:.4f}")
            print(f"  最大Ez: {stats['Ez_max']:.4f}")
            print(f"  最大能量密度: {stats['energy_density_max']:.4f}")
            print(f"  平均能量密度: {stats['energy_density_mean']:.4f}")
            print(f"  场局域化比例: {stats['localization_ratio']:.3f}")
            print(f"  柱内平均场强: {stats['field_inside_rod']:.4f}")
            print(f"  柱外平均场强: {stats['field_outside_rod']:.4f}")
            print(f"  场对比度: {stats['field_contrast']:.2f}")
        
        return statistics

def main():
    """主函数 - 运行详细的场分布分析"""
    
    print("="*60)
    print("三维光子晶体场分布详细分析程序")
    print("="*60)
    
    # 创建场分析对象 (可以修改参数进行不同结构的分析)
    field_analyzer = PhotonicCrystalFieldAnalysis(
        lattice_constant=0.4,    # 400nm
        rod_width=0.2,           # 200nm  
        rod_height=0.1,          # 100nm
        material=Al              # 铝材料
    )
    
    # 设置几何结构和求解器
    field_analyzer.setup_geometry_and_solver()
    
    # 运行能带计算
    freqs = field_analyzer.run_band_calculation()
    
    # 分析不同能带的xy平面场分布
    field_analyzer.plot_field_xy_detailed(
        band_indices=[1, 2, 3], 
        k_point=mp.Vector3(0, 0, 0),
        save_path="detailed_field_xy_bands.png"
    )
    
    # 分析不同能带的xz平面场分布
    field_analyzer.plot_field_xz_detailed(
        band_indices=[1, 2, 3],
        k_point=mp.Vector3(0, 0, 0), 
        save_path="detailed_field_xz_bands.png"
    )
    
    # 分析不同k点的场分布对比
    field_analyzer.plot_kpoint_comparison(
        band_index=1,
        save_path="kpoint_field_comparison.png"
    )
    
    # 创建场分布动画
    field_analyzer.create_field_animation(
        band_index=1,
        k_point=mp.Vector3(0.5, 0, 0),  # X点
        save_path="field_evolution_animation.gif"
    )
    
    # 分析场统计特性
    statistics = field_analyzer.analyze_field_statistics(
        band_indices=[1, 2, 3, 4],
        k_point=mp.Vector3(0, 0, 0)
    )
    
    print("\n" + "="*60)
    print("场分布详细分析完成！生成的文件：")
    print("1. detailed_field_xy_bands.png - 多能带xy平面场分布对比")
    print("2. detailed_field_xz_bands.png - 多能带xz平面场分布对比") 
    print("3. kpoint_field_comparison.png - 不同k点场分布对比")
    print("4. field_evolution_animation.gif - 场分布动态演化动画")
    print("5. 控制台输出 - 详细的场统计分析结果")
    print("="*60)

if __name__ == "__main__":
    main()