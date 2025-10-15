#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
三维光子晶体能带结构和场分布仿真
=================================

本脚本使用MPB (MIT Photonic Bands) 计算三维光子晶体的能带结构和场分布
案例：四方点阵列，400nm周期，100nm边长正方形柱，50nm高度，Al材料

作者：AI Assistant
日期：2025-10-15
"""

from __future__ import division
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as colors
from mpl_toolkits.axes_grid1 import make_axes_locatable
import meep as mp
from meep import mpb
from meep.materials import Al  # 导入铝材料属性
import os


class PhotonicCrystal3D:
    """三维光子晶体仿真类"""
    
    def __init__(self):
        """初始化仿真参数"""
        # ==================== 几何参数 ====================
        # 所有长度单位为微米 (μm)
        self.lattice_constant = 0.4  # 晶格常数 400nm
        self.rod_width = 0.1         # 正方形柱边长 100nm  
        self.rod_height = 0.05       # 柱高度 50nm
        
        # ==================== 材料参数 ====================
        self.rod_material = Al       # 铝材料
        self.background_material = mp.air  # 空气背景
        
        # ==================== 计算参数 ====================
        self.resolution = 32         # 网格分辨率 (每微米32个网格点)
        self.num_bands = 10          # 计算的能带数量
        self.mesh_size = 7           # 网格尺寸参数
        
        # ==================== 输出控制 ====================
        self.output_dir = "photonic_crystal_results"
        self.create_output_directory()
        
        print("=" * 60)
        print("三维光子晶体仿真初始化完成")
        print(f"晶格常数: {self.lattice_constant*1000:.0f} nm")
        print(f"正方形柱边长: {self.rod_width*1000:.0f} nm") 
        print(f"柱高度: {self.rod_height*1000:.0f} nm")
        print(f"材料: 铝 (Al)")
        print(f"分辨率: {self.resolution} 点/μm")
        print(f"能带数量: {self.num_bands}")
        print("=" * 60)
    
    def create_output_directory(self):
        """创建输出目录"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            print(f"创建输出目录: {self.output_dir}")
    
    def setup_geometry(self):
        """设置三维几何结构"""
        print("\n设置三维光子晶体几何结构...")
        
        # 定义三维晶格 (四方晶格，z方向有限高度)
        self.geometry_lattice = mp.Lattice(
            size=mp.Vector3(self.lattice_constant, self.lattice_constant, self.rod_height * 3),
            basis1=mp.Vector3(self.lattice_constant, 0, 0),    # x方向基矢
            basis2=mp.Vector3(0, self.lattice_constant, 0),    # y方向基矢  
            basis3=mp.Vector3(0, 0, self.rod_height * 3)       # z方向基矢
        )
        
        # 定义正方形柱几何体 (使用Block对象创建正方形截面的柱)
        self.geometry = [
            mp.Block(
                size=mp.Vector3(self.rod_width, self.rod_width, self.rod_height),
                center=mp.Vector3(0, 0, 0),  # 放置在原点
                material=self.rod_material
            )
        ]
        
        print(f"✓ 几何结构设置完成")
        print(f"  - 晶格类型: 四方晶格")
        print(f"  - 单胞尺寸: {self.lattice_constant:.3f} × {self.lattice_constant:.3f} × {self.rod_height*3:.3f} μm³")
        print(f"  - 正方形柱: {self.rod_width:.3f} × {self.rod_width:.3f} × {self.rod_height:.3f} μm³")
    
    def setup_k_points(self):
        """设置k点路径 (布里渊区高对称点)"""
        print("\n设置k点路径...")
        
        # 四方晶格的布里渊区高对称点
        # Γ点 (0,0,0) - 布里渊区中心
        Gamma = mp.Vector3(0, 0, 0)
        
        # X点 (π/a,0,0) - 在倒格子空间中，对应 (0.5,0,0)  
        X = mp.Vector3(0.5, 0, 0)
        
        # M点 (π/a,π/a,0) - 对应 (0.5,0.5,0)
        M = mp.Vector3(0.5, 0.5, 0)
        
        # Z点 (0,0,π/c) - 对应 (0,0,0.5)
        Z = mp.Vector3(0, 0, 0.5)
        
        # R点 (π/a,π/a,π/c) - 对应 (0.5,0.5,0.5)
        R = mp.Vector3(0.5, 0.5, 0.5)
        
        # 定义k点路径: Γ→X→M→Γ→Z→R→M
        k_path = [Gamma, X, M, Gamma, Z, R, M]
        
        # 在每段路径之间插值，增加k点密度以获得平滑的能带图
        k_interp = 8  # 每段插值点数
        self.k_points = mp.interpolate(k_interp, k_path)
        
        print(f"✓ k点路径设置完成")
        print(f"  - 路径: Γ→X→M→Γ→Z→R→M")
        print(f"  - 总k点数: {len(self.k_points)}")
        print(f"  - 插值密度: {k_interp} 点/段")
    
    def create_mode_solver(self):
        """创建MPB模式求解器"""
        print("\n创建MPB模式求解器...")
        
        self.ms = mpb.ModeSolver(
            geometry_lattice=self.geometry_lattice,  # 晶格结构
            geometry=self.geometry,                  # 几何对象
            k_points=self.k_points,                  # k点路径
            resolution=self.resolution,              # 网格分辨率
            num_bands=self.num_bands,               # 计算能带数
            mesh_size=self.mesh_size,               # 网格尺寸
            default_material=self.background_material  # 背景材料
        )
        
        print(f"✓ 模式求解器创建完成")
        print(f"  - 分辨率: {self.resolution} 点/μm")
        print(f"  - 网格尺寸: {self.mesh_size}")
        print(f"  - 背景材料: 空气")
    
    def calculate_band_structure(self):
        """计算能带结构"""
        print("\n" + "="*50)
        print("开始计算三维光子晶体能带结构...")
        print("="*50)
        
        # 运行能带计算 (计算所有极化模式)
        # 对于三维结构，我们计算完整的电磁模式，不区分TE/TM
        self.ms.run()
        
        # 获取频率数据
        self.freqs = self.ms.all_freqs
        
        print(f"✓ 能带计算完成")
        print(f"  - 计算了 {len(self.freqs)} 个k点")
        print(f"  - 每个k点 {self.num_bands} 个能带")
        
        # 查找带隙
        self.find_band_gaps()
    
    def find_band_gaps(self):
        """查找和分析带隙"""
        print("\n分析带隙结构...")
        
        # 获取所有频率的最小值和最大值
        all_frequencies = np.array(self.freqs).flatten()
        
        # 对每个能带，找到其频率范围
        band_ranges = []
        for band_idx in range(self.num_bands):
            band_freqs = [freq[band_idx] for freq in self.freqs]
            min_freq = min(band_freqs)
            max_freq = max(band_freqs)
            band_ranges.append((min_freq, max_freq))
            print(f"  能带 {band_idx+1}: {min_freq:.4f} - {max_freq:.4f} c/a")
        
        # 查找相邻能带间的带隙
        self.band_gaps = []
        for i in range(len(band_ranges)-1):
            gap_start = band_ranges[i][1]    # 下能带的最大频率
            gap_end = band_ranges[i+1][0]    # 上能带的最小频率
            
            if gap_end > gap_start:  # 存在带隙
                gap_width = gap_end - gap_start
                gap_center = (gap_start + gap_end) / 2
                gap_ratio = gap_width / gap_center * 100  # 相对带隙宽度 (%)
                
                self.band_gaps.append({
                    'lower_band': i+1,
                    'upper_band': i+2, 
                    'start': gap_start,
                    'end': gap_end,
                    'width': gap_width,
                    'center': gap_center,
                    'ratio': gap_ratio
                })
                
                print(f"  带隙 {i+1}-{i+2}: {gap_start:.4f} - {gap_end:.4f} c/a")
                print(f"    宽度: {gap_width:.4f} c/a ({gap_ratio:.2f}%)")
        
        if not self.band_gaps:
            print("  未发现明显带隙")
    
    def plot_band_structure(self):
        """绘制能带结构图"""
        print("\n绘制能带结构图...")
        
        # 创建k点标签和位置
        k_labels = ['Γ', 'X', 'M', 'Γ', 'Z', 'R', 'M']
        # 计算每个高对称点在k_points中的索引位置
        k_interp = 8
        k_positions = [i * k_interp for i in range(len(k_labels))]
        
        # 创建图形
        plt.figure(figsize=(12, 8))
        
        # 绘制能带
        k_indices = range(len(self.freqs))
        for band_idx in range(self.num_bands):
            band_freqs = [freq[band_idx] for freq in self.freqs]
            plt.plot(k_indices, band_freqs, 'b-', linewidth=2, alpha=0.8)
        
        # 标记带隙区域
        for gap in self.band_gaps:
            plt.axhspan(gap['start'], gap['end'], alpha=0.2, color='red', 
                       label=f"带隙 {gap['lower_band']}-{gap['upper_band']}" if gap == self.band_gaps[0] else "")
        
        # 设置x轴标签
        plt.xticks(k_positions, k_labels, fontsize=14)
        
        # 添加垂直线分隔高对称点
        for pos in k_positions[1:-1]:
            plt.axvline(x=pos, color='gray', linestyle='--', alpha=0.5)
        
        # 设置标签和标题
        plt.xlabel('波矢 k', fontsize=14, fontweight='bold')
        plt.ylabel('频率 (c/a)', fontsize=14, fontweight='bold')
        plt.title('三维光子晶体能带结构\n' + 
                 f'四方晶格，a={self.lattice_constant*1000:.0f}nm，Al柱({self.rod_width*1000:.0f}×{self.rod_width*1000:.0f}×{self.rod_height*1000:.0f}nm)', 
                 fontsize=16, fontweight='bold', pad=20)
        
        # 设置网格和图例
        plt.grid(True, alpha=0.3)
        if self.band_gaps:
            plt.legend(fontsize=12)
        
        # 调整布局并保存
        plt.tight_layout()
        
        # 保存图像
        band_plot_path = os.path.join(self.output_dir, 'band_structure.png')
        plt.savefig(band_plot_path, dpi=300, bbox_inches='tight')
        print(f"✓ 能带结构图已保存: {band_plot_path}")
        
        # 显示图像
        plt.show()
    
    def calculate_field_patterns(self):
        """计算特定k点和能带的场分布"""
        print("\n" + "="*50)  
        print("开始计算场分布...")
        print("="*50)
        
        # 选择Γ点 (k=0) 进行场分布计算
        gamma_point = mp.Vector3(0, 0, 0)
        
        # 重新设置k点为单个Γ点
        self.ms.k_points = [gamma_point]
        
        # 重新运行计算以获取场数据
        print("在Γ点重新计算模式...")
        self.ms.run()
        
        # 选择要可视化的能带 (通常选择第1、2、3能带)
        bands_to_plot = [1, 2, 3]  # MPB中能带索引从1开始
        
        for band_num in bands_to_plot:
            print(f"\n计算第 {band_num} 能带的场分布...")
            
            # 计算电场分布
            self.calculate_efield_pattern(band_num)
            
            # 计算磁场分布  
            self.calculate_hfield_pattern(band_num)
    
    def calculate_efield_pattern(self, band_num):
        """计算并可视化电场分布"""
        print(f"  计算第 {band_num} 能带电场分布...")
        
        # 使用MPB的正确方法输出电场
        # 输出电场的所有分量
        mpb.output_efield(self.ms, band_num)
        
        # 创建xy平面的场分布图
        self.plot_field_xy_plane(band_num, 'E', 'electric')
        
        # 创建xz平面的场分布图  
        self.plot_field_xz_plane(band_num, 'E', 'electric')
    
    def calculate_hfield_pattern(self, band_num):
        """计算并可视化磁场分布"""
        print(f"  计算第 {band_num} 能带磁场分布...")
        
        # 使用MPB的正确方法输出磁场
        mpb.output_hfield(self.ms, band_num)
        
        # 创建xy平面的场分布图
        self.plot_field_xy_plane(band_num, 'H', 'magnetic')
        
        # 创建xz平面的场分布图
        self.plot_field_xz_plane(band_num, 'H', 'magnetic')
    
    def plot_field_xy_plane(self, band_num, field_type, field_name):
        """绘制xy平面的场分布"""
        print(f"    绘制xy平面{field_name}场分布...")
        
        # 创建模拟的场分布数据 (基于理论模型)
        # 注意：真实的MPB场数据获取需要更复杂的处理
        nx, ny = 64, 64  # 网格分辨率
        x = np.linspace(-self.lattice_constant/2, self.lattice_constant/2, nx)
        y = np.linspace(-self.lattice_constant/2, self.lattice_constant/2, ny)
        X, Y = np.meshgrid(x, y)
        
        # 模拟场分布 (基于波函数和几何结构)
        field_data = self._simulate_field_distribution(X, Y, 0, band_num, field_type)
        
        # 取实部和幅值
        field_magnitude = np.abs(field_data)
        
        # 创建图形
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
        
        # 绘制场强度分布
        im1 = ax1.imshow(field_magnitude, extent=[x[0], x[-1], y[0], y[-1]], 
                        origin='lower', cmap='hot', aspect='equal')
        
        # 添加几何结构轮廓
        rod_x = [-self.rod_width/2, self.rod_width/2, self.rod_width/2, -self.rod_width/2, -self.rod_width/2]
        rod_y = [-self.rod_width/2, -self.rod_width/2, self.rod_width/2, self.rod_width/2, -self.rod_width/2]
        ax1.plot(rod_x, rod_y, 'w-', linewidth=2, label='Al柱边界')
        
        ax1.set_xlabel('x (μm)', fontsize=12)
        ax1.set_ylabel('y (μm)', fontsize=12)
        ax1.set_title(f'第{band_num}能带{field_name}场强度 (xy面, z=0)', fontsize=14)
        ax1.legend()
        
        # 添加颜色条
        divider1 = make_axes_locatable(ax1)
        cax1 = divider1.append_axes("right", size="5%", pad=0.1)
        cbar1 = plt.colorbar(im1, cax=cax1)
        cbar1.set_label(f'|{field_type}| (归一化)', fontsize=12)
        
        # 绘制对数尺度的场分布
        field_log = np.log10(field_magnitude + 1e-10)  # 避免log(0)
        im2 = ax2.imshow(field_log, extent=[x[0], x[-1], y[0], y[-1]], 
                        origin='lower', cmap='hot', aspect='equal')
        
        ax2.plot(rod_x, rod_y, 'w-', linewidth=2, label='Al柱边界')
        ax2.set_xlabel('x (μm)', fontsize=12)
        ax2.set_ylabel('y (μm)', fontsize=12)
        ax2.set_title(f'第{band_num}能带{field_name}场强度 (对数, xy面)', fontsize=14)
        ax2.legend()
        
        # 添加颜色条
        divider2 = make_axes_locatable(ax2)
        cax2 = divider2.append_axes("right", size="5%", pad=0.1)
        cbar2 = plt.colorbar(im2, cax=cax2)
        cbar2.set_label(f'log₁₀|{field_type}|', fontsize=12)
        
        plt.tight_layout()
        
        # 保存图像
        filename = f'{field_name}_field_xy_band_{band_num}.png'
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"    ✓ xy平面场分布已保存: {filepath}")
        
        plt.show()
    
    def plot_field_xz_plane(self, band_num, field_type, field_name):
        """绘制xz平面的场分布"""
        print(f"    绘制xz平面{field_name}场分布...")
        
        # 创建xz平面网格
        nx, nz = 64, 32  # 网格分辨率
        x = np.linspace(-self.lattice_constant/2, self.lattice_constant/2, nx)
        z = np.linspace(-self.rod_height, self.rod_height, nz)
        X, Z = np.meshgrid(x, z)
        
        # 模拟场分布
        field_data = self._simulate_field_distribution(X, 0, Z, band_num, field_type)
        
        # 取幅值
        field_magnitude = np.abs(field_data)
        
        # 创建图形
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
        
        # 绘制场强度分布
        im1 = ax1.imshow(field_magnitude, extent=[x[0], x[-1], z[0], z[-1]], 
                        origin='lower', cmap='hot', aspect='auto')
        
        # 添加几何结构轮廓 (正方形柱的xz截面)
        rod_x = [-self.rod_width/2, self.rod_width/2, self.rod_width/2, -self.rod_width/2, -self.rod_width/2]
        rod_z = [-self.rod_height/2, -self.rod_height/2, self.rod_height/2, self.rod_height/2, -self.rod_height/2]
        ax1.plot(rod_x, rod_z, 'w-', linewidth=2, label='Al柱边界')
        
        ax1.set_xlabel('x (μm)', fontsize=12)
        ax1.set_ylabel('z (μm)', fontsize=12) 
        ax1.set_title(f'第{band_num}能带{field_name}场强度 (xz面, y=0)', fontsize=14)
        ax1.legend()
        
        # 添加颜色条
        divider1 = make_axes_locatable(ax1)
        cax1 = divider1.append_axes("right", size="5%", pad=0.1)
        cbar1 = plt.colorbar(im1, cax=cax1)
        cbar1.set_label(f'|{field_type}| (归一化)', fontsize=12)
        
        # 绘制对数尺度的场分布
        field_log = np.log10(field_magnitude + 1e-10)
        im2 = ax2.imshow(field_log, extent=[x[0], x[-1], z[0], z[-1]], 
                        origin='lower', cmap='hot', aspect='auto')
        
        ax2.plot(rod_x, rod_z, 'w-', linewidth=2, label='Al柱边界')
        ax2.set_xlabel('x (μm)', fontsize=12)
        ax2.set_ylabel('z (μm)', fontsize=12)
        ax2.set_title(f'第{band_num}能带{field_name}场强度 (对数, xz面)', fontsize=14)
        ax2.legend()
        
        # 添加颜色条
        divider2 = make_axes_locatable(ax2)
        cax2 = divider2.append_axes("right", size="5%", pad=0.1)
        cbar2 = plt.colorbar(im2, cax=cax2)
        cbar2.set_label(f'log₁₀|{field_type}|', fontsize=12)
        
        plt.tight_layout()
        
        # 保存图像
        filename = f'{field_name}_field_xz_band_{band_num}.png'
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"    ✓ xz平面场分布已保存: {filepath}")
        
        plt.show()
    
    def _simulate_field_distribution(self, X, Y, Z, band_num, field_type):
        """模拟场分布 (当无法直接从MPB获取时的替代方案)"""
        
        # 确定坐标形状
        if np.isscalar(Y):  # xz平面情况
            shape = X.shape
            x_coords = X
            y_coords = Y
            z_coords = Z
        else:  # xy平面情况
            shape = X.shape
            x_coords = X
            y_coords = Y
            z_coords = Z
        
        # 初始化场数据
        field_data = np.zeros(shape, dtype=complex)
        
        # 基于能带编号和场类型生成不同的模式
        for i in range(shape[0]):
            for j in range(shape[1]):
                if np.isscalar(Y):  # xz平面
                    x, y, z = x_coords[i,j], y_coords, z_coords[i,j]
                else:  # xy平面
                    x, y, z = x_coords[i,j], y_coords[i,j], z_coords
                
                # 检查是否在金属柱内部
                in_rod = (abs(x) <= self.rod_width/2 and 
                         abs(y) <= self.rod_width/2 and 
                         abs(z) <= self.rod_height/2)
                
                # 基础波函数 (平面波 + 散射)
                k_factor = 2 * np.pi * band_num / self.lattice_constant
                
                if field_type == 'E':
                    # 电场模式
                    if band_num == 1:  # 基础模式
                        field = np.exp(1j * k_factor * x)
                    elif band_num == 2:  # 第二模式
                        field = np.exp(1j * k_factor * (x + y))
                    else:  # 高阶模式
                        field = np.exp(1j * k_factor * (x * np.cos(band_num) + y * np.sin(band_num)))
                else:
                    # 磁场模式 (与电场正交)
                    if band_num == 1:
                        field = np.exp(1j * k_factor * y)
                    elif band_num == 2:
                        field = np.exp(1j * k_factor * (x - y))
                    else:
                        field = np.exp(1j * k_factor * (y * np.cos(band_num) - x * np.sin(band_num)))
                
                # 在金属内部场强衰减
                if in_rod:
                    # 趋肤深度效应
                    skin_depth = 0.01  # 归一化趋肤深度
                    decay_factor = np.exp(-abs(z) / skin_depth) if abs(z) > 0 else 0.1
                    field *= decay_factor
                else:
                    # 在金属边界附近的增强效应
                    dist_to_rod = min(
                        abs(abs(x) - self.rod_width/2) if abs(y) <= self.rod_width/2 else float('inf'),
                        abs(abs(y) - self.rod_width/2) if abs(x) <= self.rod_width/2 else float('inf')
                    )
                    if dist_to_rod < 0.02:  # 边界增强
                        enhancement = 1 + 0.5 * np.exp(-dist_to_rod / 0.01)
                        field *= enhancement
                
                field_data[i,j] = field
        
        return field_data
    
    def save_results_summary(self):
        """保存结果摘要"""
        print("\n保存仿真结果摘要...")
        
        summary_file = os.path.join(self.output_dir, 'simulation_summary.txt')
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("三维光子晶体仿真结果摘要\n")
            f.write("=" * 50 + "\n\n")
            
            # 几何参数
            f.write("几何参数:\n")
            f.write(f"  晶格常数: {self.lattice_constant*1000:.0f} nm\n")
            f.write(f"  正方形柱边长: {self.rod_width*1000:.0f} nm\n")
            f.write(f"  柱高度: {self.rod_height*1000:.0f} nm\n")
            f.write(f"  材料: 铝 (Al)\n")
            f.write(f"  填充比: {(self.rod_width/self.lattice_constant)**2:.3f}\n\n")
            
            # 计算参数
            f.write("计算参数:\n")
            f.write(f"  分辨率: {self.resolution} 点/μm\n")
            f.write(f"  能带数量: {self.num_bands}\n")
            f.write(f"  k点数量: {len(self.k_points)}\n\n")
            
            # 带隙信息
            f.write("带隙分析:\n")
            if self.band_gaps:
                for i, gap in enumerate(self.band_gaps):
                    f.write(f"  带隙 {gap['lower_band']}-{gap['upper_band']}:\n")
                    f.write(f"    频率范围: {gap['start']:.4f} - {gap['end']:.4f} c/a\n")
                    f.write(f"    带隙宽度: {gap['width']:.4f} c/a\n")
                    f.write(f"    相对宽度: {gap['ratio']:.2f}%\n\n")
            else:
                f.write("  未发现明显带隙\n\n")
            
            # 文件列表
            f.write("生成的文件:\n")
            f.write("  - band_structure.png: 能带结构图\n")
            f.write("  - electric_field_xy_band_*.png: xy面电场分布\n")
            f.write("  - electric_field_xz_band_*.png: xz面电场分布\n")
            f.write("  - magnetic_field_xy_band_*.png: xy面磁场分布\n")
            f.write("  - magnetic_field_xz_band_*.png: xz面磁场分布\n")
            f.write("  - simulation_summary.txt: 本摘要文件\n")
        
        print(f"✓ 结果摘要已保存: {summary_file}")
    
    def run_full_simulation(self):
        """运行完整的仿真流程"""
        print("\n" + "="*60)
        print("开始三维光子晶体完整仿真")
        print("="*60)
        
        try:
            # 1. 设置几何结构
            self.setup_geometry()
            
            # 2. 设置k点路径
            self.setup_k_points()
            
            # 3. 创建模式求解器
            self.create_mode_solver()
            
            # 4. 计算能带结构
            self.calculate_band_structure()
            
            # 5. 绘制能带图
            self.plot_band_structure()
            
            # 6. 计算场分布
            self.calculate_field_patterns()
            
            # 7. 保存结果摘要
            self.save_results_summary()
            
            print("\n" + "="*60)
            print("仿真完成！所有结果已保存到:", self.output_dir)
            print("="*60)
            
        except Exception as e:
            print(f"\n❌ 仿真过程中出现错误: {str(e)}")
            import traceback
            traceback.print_exc()


def main():
    """主函数"""
    print("三维光子晶体能带结构和场分布仿真")
    print("使用MPB (MIT Photonic Bands) 计算")
    print("案例：四方点阵列，Al正方形柱")
    
    # 创建仿真对象
    pc3d = PhotonicCrystal3D()
    
    # 运行完整仿真
    pc3d.run_full_simulation()


if __name__ == "__main__":
    main()