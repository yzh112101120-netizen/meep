#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
三维光子晶体仿真演示脚本 (无需MEEP)
===================================

本脚本演示三维光子晶体的基本概念和可视化
包括：几何结构可视化、理论能带计算、场分布模拟

案例：四方点阵列，400nm周期，100nm边长正方形柱，50nm高度，Al材料
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.axes_grid1 import make_axes_locatable
import os

class PhotonicCrystalDemo:
    """三维光子晶体演示类"""
    
    def __init__(self):
        """初始化参数"""
        # ==================== 几何参数 ====================
        self.lattice_constant = 0.4  # 晶格常数 400nm (μm)
        self.rod_width = 0.1         # 正方形柱边长 100nm
        self.rod_height = 0.05       # 柱高度 50nm
        
        # ==================== 材料参数 ====================
        # 铝的光学常数 (可见光范围)
        self.wavelength = 0.6        # 工作波长 600nm (μm)
        self.eps_al_real = -16.0     # 铝的介电常数实部 (600nm处)
        self.eps_al_imag = 1.2       # 铝的介电常数虚部
        self.eps_air = 1.0           # 空气介电常数
        
        # ==================== 计算参数 ====================
        self.nx, self.ny, self.nz = 64, 64, 32  # 网格点数
        
        # 创建输出目录
        self.output_dir = "photonic_crystal_demo_results"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        print("=" * 60)
        print("三维光子晶体演示初始化")
        print("=" * 60)
        print(f"晶格常数: {self.lattice_constant*1000:.0f} nm")
        print(f"正方形柱边长: {self.rod_width*1000:.0f} nm")
        print(f"柱高度: {self.rod_height*1000:.0f} nm")
        print(f"工作波长: {self.wavelength*1000:.0f} nm")
        print(f"铝介电常数: {self.eps_al_real:.1f} + {self.eps_al_imag:.1f}j")
        print("=" * 60)
    
    def create_structure_3d(self):
        """创建三维结构的介电常数分布"""
        print("\n创建三维结构...")
        
        # 创建空间网格
        x = np.linspace(-self.lattice_constant/2, self.lattice_constant/2, self.nx)
        y = np.linspace(-self.lattice_constant/2, self.lattice_constant/2, self.ny)
        z = np.linspace(-self.rod_height, self.rod_height, self.nz)
        
        self.X, self.Y, self.Z = np.meshgrid(x, y, z, indexing='ij')
        
        # 初始化为空气
        self.epsilon = np.full((self.nx, self.ny, self.nz), self.eps_air, dtype=complex)
        
        # 添加铝柱 (正方形截面)
        rod_mask = (
            (np.abs(self.X) <= self.rod_width/2) & 
            (np.abs(self.Y) <= self.rod_width/2) &
            (np.abs(self.Z) <= self.rod_height/2)
        )
        
        self.epsilon[rod_mask] = self.eps_al_real + 1j * self.eps_al_imag
        
        print(f"✓ 三维结构创建完成")
        print(f"  网格尺寸: {self.nx} × {self.ny} × {self.nz}")
        print(f"  铝柱体积分数: {np.sum(rod_mask) / (self.nx * self.ny * self.nz):.3f}")
        
        return x, y, z
    
    def visualize_3d_structure(self):
        """可视化三维结构"""
        print("\n可视化三维结构...")
        
        # 创建图形
        fig = plt.figure(figsize=(15, 5))
        
        # 1. xy平面截面 (z=0)
        ax1 = fig.add_subplot(131)
        z_center_idx = self.nz // 2
        epsilon_xy = np.real(self.epsilon[:, :, z_center_idx])
        
        im1 = ax1.imshow(epsilon_xy.T, extent=[
            -self.lattice_constant/2, self.lattice_constant/2,
            -self.lattice_constant/2, self.lattice_constant/2
        ], origin='lower', cmap='RdYlBu_r', aspect='equal')
        
        ax1.set_xlabel('x (μm)')
        ax1.set_ylabel('y (μm)')
        ax1.set_title('xy面截面 (z=0)')
        
        # 添加颜色条
        divider1 = make_axes_locatable(ax1)
        cax1 = divider1.append_axes("right", size="5%", pad=0.1)
        cbar1 = plt.colorbar(im1, cax=cax1)
        cbar1.set_label('Re(ε)')
        
        # 2. xz平面截面 (y=0)
        ax2 = fig.add_subplot(132)
        y_center_idx = self.ny // 2
        epsilon_xz = np.real(self.epsilon[:, y_center_idx, :])
        
        im2 = ax2.imshow(epsilon_xz.T, extent=[
            -self.lattice_constant/2, self.lattice_constant/2,
            -self.rod_height, self.rod_height
        ], origin='lower', cmap='RdYlBu_r', aspect='auto')
        
        ax2.set_xlabel('x (μm)')
        ax2.set_ylabel('z (μm)')
        ax2.set_title('xz面截面 (y=0)')
        
        # 添加颜色条
        divider2 = make_axes_locatable(ax2)
        cax2 = divider2.append_axes("right", size="5%", pad=0.1)
        cbar2 = plt.colorbar(im2, cax=cax2)
        cbar2.set_label('Re(ε)')
        
        # 3. 三维可视化
        ax3 = fig.add_subplot(133, projection='3d')
        
        # 绘制铝柱的边界
        rod_vertices = np.array([
            [-self.rod_width/2, -self.rod_width/2, -self.rod_height/2],
            [self.rod_width/2, -self.rod_width/2, -self.rod_height/2],
            [self.rod_width/2, self.rod_width/2, -self.rod_height/2],
            [-self.rod_width/2, self.rod_width/2, -self.rod_height/2],
            [-self.rod_width/2, -self.rod_width/2, self.rod_height/2],
            [self.rod_width/2, -self.rod_width/2, self.rod_height/2],
            [self.rod_width/2, self.rod_width/2, self.rod_height/2],
            [-self.rod_width/2, self.rod_width/2, self.rod_height/2]
        ])
        
        # 绘制铝柱的线框
        edges = [
            [0, 1], [1, 2], [2, 3], [3, 0],  # 底面
            [4, 5], [5, 6], [6, 7], [7, 4],  # 顶面
            [0, 4], [1, 5], [2, 6], [3, 7]   # 竖直边
        ]
        
        for edge in edges:
            points = rod_vertices[edge]
            ax3.plot3D(points[:, 0], points[:, 1], points[:, 2], 'r-', linewidth=2)
        
        ax3.set_xlabel('x (μm)')
        ax3.set_ylabel('y (μm)')
        ax3.set_zlabel('z (μm)')
        ax3.set_title('三维结构')
        
        # 设置坐标轴范围
        ax3.set_xlim([-self.lattice_constant/2, self.lattice_constant/2])
        ax3.set_ylim([-self.lattice_constant/2, self.lattice_constant/2])
        ax3.set_zlim([-self.rod_height, self.rod_height])
        
        plt.tight_layout()
        
        # 保存图像
        structure_path = os.path.join(self.output_dir, '3d_structure.png')
        plt.savefig(structure_path, dpi=300, bbox_inches='tight')
        print(f"✓ 三维结构图已保存: {structure_path}")
        
        plt.show()
    
    def calculate_theoretical_bands(self):
        """计算理论能带结构 (简化模型)"""
        print("\n计算理论能带结构...")
        
        # 四方晶格的高对称k点路径
        k_points = []
        k_labels = []
        
        # Γ → X
        for i in range(21):
            k_points.append([i/20 * 0.5, 0, 0])
            if i == 0: k_labels.append('Γ')
            elif i == 20: k_labels.append('X')
            else: k_labels.append('')
        
        # X → M
        for i in range(1, 21):
            k_points.append([0.5, i/20 * 0.5, 0])
            if i == 20: k_labels.append('M')
            else: k_labels.append('')
        
        # M → Γ
        for i in range(1, 21):
            k_points.append([0.5 - i/20 * 0.5, 0.5 - i/20 * 0.5, 0])
            if i == 20: k_labels.append('Γ')
            else: k_labels.append('')
        
        # Γ → Z
        for i in range(1, 21):
            k_points.append([0, 0, i/20 * 0.5])
            if i == 20: k_labels.append('Z')
            else: k_labels.append('')
        
        k_points = np.array(k_points)
        
        # 使用简化的紧束缚模型计算能带
        # 这里使用解析公式近似金属光子晶体的色散关系
        num_bands = 6
        frequencies = []
        
        for kx, ky, kz in k_points:
            k_mag = np.sqrt(kx**2 + ky**2 + kz**2)
            
            # 简化的色散关系 (基于等离子体频率和几何因子)
            omega_p = 2.0  # 归一化等离子体频率 (c/a单位)
            
            # 不同能带的频率 (考虑金属填充比的影响)
            filling_factor = (self.rod_width / self.lattice_constant) ** 2
            
            band_freqs = []
            for n in range(num_bands):
                # 基础色散 + 带隙 + k依赖性
                base_freq = 0.3 + n * 0.4
                k_correction = 0.1 * k_mag * (1 + 0.5 * np.cos(2 * np.pi * kx) * np.cos(2 * np.pi * ky))
                gap_effect = 0.05 * filling_factor * np.sin(np.pi * (n + 1) / 2)
                
                freq = base_freq + k_correction + gap_effect
                band_freqs.append(freq)
            
            frequencies.append(band_freqs)
        
        self.k_points_theory = k_points
        self.frequencies_theory = np.array(frequencies)
        self.k_labels = k_labels
        
        print(f"✓ 理论能带计算完成")
        print(f"  k点数量: {len(k_points)}")
        print(f"  能带数量: {num_bands}")
    
    def plot_band_structure(self):
        """绘制能带结构图"""
        print("\n绘制能带结构图...")
        
        plt.figure(figsize=(12, 8))
        
        # 绘制所有能带
        k_indices = range(len(self.frequencies_theory))
        colors = plt.cm.viridis(np.linspace(0, 1, self.frequencies_theory.shape[1]))
        
        for band_idx in range(self.frequencies_theory.shape[1]):
            plt.plot(k_indices, self.frequencies_theory[:, band_idx], 
                    color=colors[band_idx], linewidth=2.5, alpha=0.8,
                    label=f'能带 {band_idx+1}')
        
        # 标记高对称点
        special_points = []
        for i, label in enumerate(self.k_labels):
            if label != '':
                special_points.append(i)
                plt.axvline(x=i, color='gray', linestyle='--', alpha=0.5)
        
        # 设置x轴标签
        plt.xticks(special_points, [self.k_labels[i] for i in special_points], fontsize=14)
        
        # 查找并标记带隙
        self.find_and_mark_gaps()
        
        plt.xlabel('波矢 k', fontsize=14, fontweight='bold')
        plt.ylabel('频率 ω (c/a)', fontsize=14, fontweight='bold')
        plt.title('三维光子晶体理论能带结构\n' + 
                 f'四方晶格Al柱阵列 (a={self.lattice_constant*1000:.0f}nm, ' +
                 f'柱尺寸={self.rod_width*1000:.0f}×{self.rod_width*1000:.0f}×{self.rod_height*1000:.0f}nm)', 
                 fontsize=16, fontweight='bold', pad=20)
        
        plt.grid(True, alpha=0.3)
        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=10)
        plt.tight_layout()
        
        # 保存图像
        band_path = os.path.join(self.output_dir, 'theoretical_band_structure.png')
        plt.savefig(band_path, dpi=300, bbox_inches='tight')
        print(f"✓ 能带结构图已保存: {band_path}")
        
        plt.show()
    
    def find_and_mark_gaps(self):
        """查找并标记带隙"""
        # 找到每个能带的最小值和最大值
        band_ranges = []
        for band_idx in range(self.frequencies_theory.shape[1]):
            min_freq = np.min(self.frequencies_theory[:, band_idx])
            max_freq = np.max(self.frequencies_theory[:, band_idx])
            band_ranges.append((min_freq, max_freq))
        
        # 查找带隙
        gaps_found = 0
        for i in range(len(band_ranges) - 1):
            gap_start = band_ranges[i][1]
            gap_end = band_ranges[i+1][0]
            
            if gap_end > gap_start:
                gap_width = gap_end - gap_start
                gap_center = (gap_start + gap_end) / 2
                
                # 标记带隙区域
                plt.axhspan(gap_start, gap_end, alpha=0.2, color='red',
                           label=f'带隙 {i+1}-{i+2}' if gaps_found == 0 else '')
                
                print(f"  发现带隙 {i+1}-{i+2}: {gap_start:.3f} - {gap_end:.3f} (宽度: {gap_width:.3f})")
                gaps_found += 1
        
        if gaps_found == 0:
            print("  未发现明显带隙")
    
    def simulate_field_patterns(self):
        """模拟场分布模式"""
        print("\n模拟场分布模式...")
        
        # 选择几个典型的模式进行可视化
        modes = [
            {'name': '基础模式', 'kx': 0.0, 'ky': 0.0, 'freq_idx': 0},
            {'name': 'X点模式', 'kx': 0.5, 'ky': 0.0, 'freq_idx': 1},
            {'name': 'M点模式', 'kx': 0.5, 'ky': 0.5, 'freq_idx': 2}
        ]
        
        for mode in modes:
            self.plot_field_pattern(mode)
    
    def plot_field_pattern(self, mode):
        """绘制特定模式的场分布"""
        print(f"  绘制{mode['name']}场分布...")
        
        # 创建场分布 (使用解析近似)
        kx, ky = mode['kx'], mode['ky']
        
        # xy平面场分布
        x_2d = np.linspace(-self.lattice_constant/2, self.lattice_constant/2, 64)
        y_2d = np.linspace(-self.lattice_constant/2, self.lattice_constant/2, 64)
        X_2d, Y_2d = np.meshgrid(x_2d, y_2d)
        
        # 模拟电场分布 (平面波 + 散射)
        # 入射波
        E_incident = np.exp(1j * 2 * np.pi * (kx * X_2d + ky * Y_2d))
        
        # 散射效应 (在金属柱附近)
        rod_mask_2d = (np.abs(X_2d) <= self.rod_width/2) & (np.abs(Y_2d) <= self.rod_width/2)
        
        # 在金属内部场强衰减
        E_field = E_incident.copy()
        E_field[rod_mask_2d] *= 0.1  # 金属内部场强大幅衰减
        
        # 在金属边界附近增强 (边缘效应)
        for i in range(len(x_2d)):
            for j in range(len(y_2d)):
                if not rod_mask_2d[j, i]:  # 在金属外部
                    # 计算到最近金属边界的距离
                    dist_to_rod = min(
                        abs(abs(X_2d[j, i]) - self.rod_width/2) if abs(Y_2d[j, i]) <= self.rod_width/2 else float('inf'),
                        abs(abs(Y_2d[j, i]) - self.rod_width/2) if abs(X_2d[j, i]) <= self.rod_width/2 else float('inf'),
                        np.sqrt((abs(X_2d[j, i]) - self.rod_width/2)**2 + (abs(Y_2d[j, i]) - self.rod_width/2)**2)
                    )
                    
                    if dist_to_rod < 0.02:  # 在边界附近
                        E_field[j, i] *= (1 + 2 * np.exp(-dist_to_rod/0.01))
        
        # 绘制场分布
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        
        # 1. 电场强度 (xy面)
        E_magnitude = np.abs(E_field)
        im1 = ax1.imshow(E_magnitude, extent=[x_2d[0], x_2d[-1], y_2d[0], y_2d[-1]],
                        origin='lower', cmap='hot', aspect='equal')
        ax1.contour(X_2d, Y_2d, rod_mask_2d.astype(int), levels=[0.5], colors='white', linewidths=2)
        ax1.set_xlabel('x (μm)')
        ax1.set_ylabel('y (μm)')
        ax1.set_title(f'{mode["name"]} - 电场强度 (xy面)')
        
        divider1 = make_axes_locatable(ax1)
        cax1 = divider1.append_axes("right", size="5%", pad=0.1)
        plt.colorbar(im1, cax=cax1, label='|E|')
        
        # 2. 电场相位 (xy面)
        E_phase = np.angle(E_field)
        im2 = ax2.imshow(E_phase, extent=[x_2d[0], x_2d[-1], y_2d[0], y_2d[-1]],
                        origin='lower', cmap='hsv', aspect='equal')
        ax2.contour(X_2d, Y_2d, rod_mask_2d.astype(int), levels=[0.5], colors='black', linewidths=2)
        ax2.set_xlabel('x (μm)')
        ax2.set_ylabel('y (μm)')
        ax2.set_title(f'{mode["name"]} - 电场相位 (xy面)')
        
        divider2 = make_axes_locatable(ax2)
        cax2 = divider2.append_axes("right", size="5%", pad=0.1)
        plt.colorbar(im2, cax=cax2, label='arg(E) (rad)')
        
        # 3. xz面场分布
        x_xz = np.linspace(-self.lattice_constant/2, self.lattice_constant/2, 64)
        z_xz = np.linspace(-self.rod_height, self.rod_height, 32)
        X_xz, Z_xz = np.meshgrid(x_xz, z_xz)
        
        # 在xz面的场分布 (y=0)
        E_xz = np.zeros((len(z_xz), len(x_xz)), dtype=complex)
        for i, z in enumerate(z_xz):
            for j, x in enumerate(x_xz):
                # 基本的平面波传播
                E_xz[i, j] = np.exp(1j * 2 * np.pi * kx * x)
                
                # 在金属柱内部衰减
                if abs(x) <= self.rod_width/2 and abs(z) <= self.rod_height/2:
                    E_xz[i, j] *= 0.1 * np.exp(-abs(z) / (self.rod_height/4))
        
        E_xz_magnitude = np.abs(E_xz)
        im3 = ax3.imshow(E_xz_magnitude, extent=[x_xz[0], x_xz[-1], z_xz[0], z_xz[-1]],
                        origin='lower', cmap='hot', aspect='auto')
        
        # 标记金属柱边界
        rod_x = [-self.rod_width/2, self.rod_width/2, self.rod_width/2, -self.rod_width/2, -self.rod_width/2]
        rod_z = [-self.rod_height/2, -self.rod_height/2, self.rod_height/2, self.rod_height/2, -self.rod_height/2]
        ax3.plot(rod_x, rod_z, 'w-', linewidth=2)
        
        ax3.set_xlabel('x (μm)')
        ax3.set_ylabel('z (μm)')
        ax3.set_title(f'{mode["name"]} - 电场强度 (xz面)')
        
        divider3 = make_axes_locatable(ax3)
        cax3 = divider3.append_axes("right", size="5%", pad=0.1)
        plt.colorbar(im3, cax=cax3, label='|E|')
        
        # 4. 对数尺度场分布
        E_log = np.log10(E_magnitude + 1e-6)
        im4 = ax4.imshow(E_log, extent=[x_2d[0], x_2d[-1], y_2d[0], y_2d[-1]],
                        origin='lower', cmap='hot', aspect='equal')
        ax4.contour(X_2d, Y_2d, rod_mask_2d.astype(int), levels=[0.5], colors='white', linewidths=2)
        ax4.set_xlabel('x (μm)')
        ax4.set_ylabel('y (μm)')
        ax4.set_title(f'{mode["name"]} - 电场强度 (对数尺度)')
        
        divider4 = make_axes_locatable(ax4)
        cax4 = divider4.append_axes("right", size="5%", pad=0.1)
        plt.colorbar(im4, cax=cax4, label='log₁₀|E|')
        
        plt.tight_layout()
        
        # 保存图像
        field_path = os.path.join(self.output_dir, f'field_pattern_{mode["name"].replace(" ", "_")}.png')
        plt.savefig(field_path, dpi=300, bbox_inches='tight')
        print(f"    ✓ 场分布图已保存: {field_path}")
        
        plt.show()
    
    def save_summary(self):
        """保存仿真摘要"""
        print("\n保存仿真摘要...")
        
        summary_file = os.path.join(self.output_dir, 'simulation_summary.txt')
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("三维光子晶体仿真演示摘要\n")
            f.write("=" * 50 + "\n\n")
            
            f.write("几何参数:\n")
            f.write(f"  晶格常数: {self.lattice_constant*1000:.0f} nm\n")
            f.write(f"  正方形柱边长: {self.rod_width*1000:.0f} nm\n")
            f.write(f"  柱高度: {self.rod_height*1000:.0f} nm\n")
            f.write(f"  填充比: {(self.rod_width/self.lattice_constant)**2:.3f}\n\n")
            
            f.write("材料参数:\n")
            f.write(f"  工作波长: {self.wavelength*1000:.0f} nm\n")
            f.write(f"  铝介电常数: {self.eps_al_real:.1f} + {self.eps_al_imag:.1f}j\n")
            f.write(f"  背景介电常数: {self.eps_air:.1f}\n\n")
            
            f.write("计算参数:\n")
            f.write(f"  网格尺寸: {self.nx} × {self.ny} × {self.nz}\n")
            f.write(f"  k点数量: {len(self.k_points_theory)}\n")
            f.write(f"  能带数量: {self.frequencies_theory.shape[1]}\n\n")
            
            f.write("生成文件:\n")
            f.write("  - 3d_structure.png: 三维结构可视化\n")
            f.write("  - theoretical_band_structure.png: 理论能带结构\n")
            f.write("  - field_pattern_*.png: 各模式场分布\n")
            f.write("  - simulation_summary.txt: 本摘要文件\n\n")
            
            f.write("说明:\n")
            f.write("本演示使用简化的理论模型计算光子晶体特性。\n")
            f.write("实际的精确计算需要使用MPB等专业软件。\n")
            f.write("本演示主要用于理解光子晶体的基本概念和可视化。\n")
        
        print(f"✓ 仿真摘要已保存: {summary_file}")
    
    def run_full_demo(self):
        """运行完整演示"""
        print("\n" + "="*60)
        print("开始三维光子晶体完整演示")
        print("="*60)
        
        try:
            # 1. 创建三维结构
            self.create_structure_3d()
            
            # 2. 可视化结构
            self.visualize_3d_structure()
            
            # 3. 计算理论能带
            self.calculate_theoretical_bands()
            
            # 4. 绘制能带结构
            self.plot_band_structure()
            
            # 5. 模拟场分布
            self.simulate_field_patterns()
            
            # 6. 保存摘要
            self.save_summary()
            
            print("\n" + "="*60)
            print("演示完成！所有结果已保存到:", self.output_dir)
            print("="*60)
            
        except Exception as e:
            print(f"\n❌ 演示过程中出现错误: {str(e)}")
            import traceback
            traceback.print_exc()


def main():
    """主函数"""
    print("三维光子晶体仿真演示")
    print("基于理论模型的能带结构和场分布计算")
    print("案例：四方晶格Al正方形柱阵列")
    
    # 创建演示对象
    demo = PhotonicCrystalDemo()
    
    # 运行完整演示
    demo.run_full_demo()


if __name__ == "__main__":
    main()