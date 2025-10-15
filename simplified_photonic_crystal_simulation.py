#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版三维光子晶体仿真脚本
不依赖MPB，使用简化的物理模型进行仿真
适用于学习和理解光子晶体的基本概念
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# 设置中文字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class PhotonicCrystalSimulator:
    """光子晶体仿真器类"""
    
    def __init__(self, lattice_constant=400e-9, pillar_width=200e-9, pillar_height=150e-9):
        """
        初始化光子晶体仿真器
        
        参数:
        - lattice_constant: 晶格常数 (m)
        - pillar_width: 柱宽度 (m)
        - pillar_height: 柱高度 (m)
        """
        self.lattice_constant = lattice_constant
        self.pillar_width = pillar_width
        self.pillar_height = pillar_height
        
        # 材料参数
        self.air_epsilon = 1.0  # 空气介电常数
        self.metal_epsilon = -100 + 1j  # 金属介电常数（简化模型）
        
        print(f"光子晶体仿真器初始化完成")
        print(f"晶格常数: {lattice_constant*1e9:.0f} nm")
        print(f"柱尺寸: {pillar_width*1e9:.0f}×{pillar_width*1e9:.0f}×{pillar_height*1e9:.0f} nm³")
    
    def create_structure(self, nx=64, ny=64, nz=64):
        """
        创建光子晶体结构
        
        参数:
        - nx, ny, nz: 网格分辨率
        
        返回:
        - structure: 3D结构数组
        - x, y, z: 坐标网格
        """
        # 创建坐标网格
        x = np.linspace(-self.lattice_constant/2, self.lattice_constant/2, nx)
        y = np.linspace(-self.lattice_constant/2, self.lattice_constant/2, ny)
        z = np.linspace(-self.lattice_constant/2, self.lattice_constant/2, nz)
        X, Y, Z = np.meshgrid(x, y, z, indexing='ij')
        
        # 初始化结构（空气）
        structure = np.ones((nx, ny, nz), dtype=complex) * self.air_epsilon
        
        # 创建柱结构
        for i in range(nx):
            for j in range(ny):
                for k in range(nz):
                    if (abs(X[i,j,k]) < self.pillar_width/2 and 
                        abs(Y[i,j,k]) < self.pillar_width/2 and
                        abs(Z[i,j,k]) < self.pillar_height/2):
                        structure[i,j,k] = self.metal_epsilon
        
        return structure, x, y, z
    
    def calculate_band_structure(self, structure, k_points):
        """
        计算能带结构（简化模型）
        
        参数:
        - structure: 3D结构数组
        - k_points: k点列表
        
        返回:
        - frequencies: 频率数组
        """
        # 简化的能带计算（基于有效介质理论）
        frequencies = []
        
        for k in k_points:
            # 计算有效介电常数
            epsilon_eff = self.calculate_effective_epsilon(structure, k)
            
            # 计算频率（简化公式）
            omega = np.sqrt(np.real(epsilon_eff)) * np.linalg.norm(k) * 3e8 / (2 * np.pi)
            frequencies.append(omega)
        
        return np.array(frequencies)
    
    def calculate_effective_epsilon(self, structure, k):
        """
        计算有效介电常数（简化模型）
        """
        # 体积平均
        epsilon_avg = np.mean(structure)
        
        # 考虑k方向的各向异性
        k_norm = np.linalg.norm(k)
        if k_norm > 0:
            k_unit = k / k_norm
            # 简化的各向异性修正
            anisotropy_factor = 1 + 0.1 * np.dot(k_unit, [1, 1, 1])
            epsilon_eff = epsilon_avg * anisotropy_factor
        else:
            epsilon_eff = epsilon_avg
        
        return epsilon_eff
    
    def calculate_field_distribution(self, structure, frequency, plane='xy', slice_pos=0):
        """
        计算场分布（简化模型）
        
        参数:
        - structure: 3D结构数组
        - frequency: 频率
        - plane: 截面平面 ('xy', 'xz', 'yz')
        - slice_pos: 截面位置
        
        返回:
        - field: 场分布数组
        - coords: 坐标数组
        """
        nx, ny, nz = structure.shape
        
        if plane == 'xy':
            # XY截面
            field = np.zeros((ny, nx), dtype=complex)
            coords = (np.linspace(-self.lattice_constant/2, self.lattice_constant/2, nx),
                     np.linspace(-self.lattice_constant/2, self.lattice_constant/2, ny))
            
            for i in range(nx):
                for j in range(ny):
                    k = 2 * np.pi * frequency / 3e8
                    phase = k * (coords[0][i] + coords[1][j])
                    
                    if structure[i, j, nz//2] == self.metal_epsilon:
                        field[j, i] = 0.1 * np.exp(1j * phase)
                    else:
                        field[j, i] = np.exp(1j * phase)
        
        elif plane == 'xz':
            # XZ截面
            field = np.zeros((nz, nx), dtype=complex)
            coords = (np.linspace(-self.lattice_constant/2, self.lattice_constant/2, nx),
                     np.linspace(-self.lattice_constant/2, self.lattice_constant/2, nz))
            
            for i in range(nx):
                for k in range(nz):
                    k_wave = 2 * np.pi * frequency / 3e8
                    phase = k_wave * (coords[0][i] + coords[1][k])
                    
                    if structure[i, ny//2, k] == self.metal_epsilon:
                        field[k, i] = 0.1 * np.exp(1j * phase)
                    else:
                        field[k, i] = np.exp(1j * phase)
        
        return field, coords
    
    def plot_band_diagram(self, k_points, frequencies):
        """绘制能带图"""
        plt.figure(figsize=(10, 6))
        
        # 绘制能带
        plt.plot(frequencies, 'b-', linewidth=2, label='能带')
        
        # 设置图形属性
        plt.xlabel('k点索引', fontsize=12)
        plt.ylabel('频率 (Hz)', fontsize=12)
        plt.title('光子晶体能带图\n四方点阵列结构', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.legend()
        
        # 添加参数信息
        info_text = f'晶格常数: {self.lattice_constant*1e9:.0f}nm\n'
        info_text += f'柱尺寸: {self.pillar_width*1e9:.0f}×{self.pillar_width*1e9:.0f}×{self.pillar_height*1e9:.0f}nm³'
        
        plt.text(0.02, 0.98, info_text, transform=plt.gca().transAxes, 
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8),
                fontsize=10)
        
        plt.tight_layout()
        plt.savefig('simplified_band_diagram.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_field_distribution(self, field, coords, plane='xy', title='场分布'):
        """绘制场分布图"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # 场幅度
        im1 = ax1.imshow(np.abs(field), extent=[coords[0][0]*1e9, coords[0][-1]*1e9,
                                               coords[1][0]*1e9, coords[1][-1]*1e9],
                        origin='lower', cmap='hot', aspect='equal')
        ax1.set_xlabel('x (nm)', fontsize=12)
        ax1.set_ylabel('y (nm)' if plane == 'xy' else 'z (nm)', fontsize=12)
        ax1.set_title(f'{title} - 幅度', fontsize=12)
        plt.colorbar(im1, ax=ax1)
        
        # 场相位
        im2 = ax2.imshow(np.angle(field), extent=[coords[0][0]*1e9, coords[0][-1]*1e9,
                                                 coords[1][0]*1e9, coords[1][-1]*1e9],
                        origin='lower', cmap='hsv', aspect='equal')
        ax2.set_xlabel('x (nm)', fontsize=12)
        ax2.set_ylabel('y (nm)' if plane == 'xy' else 'z (nm)', fontsize=12)
        ax2.set_title(f'{title} - 相位', fontsize=12)
        plt.colorbar(im2, ax=ax2)
        
        # 添加柱的轮廓
        if plane == 'xy':
            pillar_x = [-self.pillar_width/2*1e9, self.pillar_width/2*1e9, 
                       self.pillar_width/2*1e9, -self.pillar_width/2*1e9, -self.pillar_width/2*1e9]
            pillar_y = [-self.pillar_width/2*1e9, -self.pillar_width/2*1e9, 
                       self.pillar_width/2*1e9, self.pillar_width/2*1e9, -self.pillar_width/2*1e9]
        else:  # xz
            pillar_x = [-self.pillar_width/2*1e9, self.pillar_width/2*1e9, 
                       self.pillar_width/2*1e9, -self.pillar_width/2*1e9, -self.pillar_width/2*1e9]
            pillar_y = [-self.pillar_height/2*1e9, -self.pillar_height/2*1e9, 
                       self.pillar_height/2*1e9, self.pillar_height/2*1e9, -self.pillar_height/2*1e9]
        
        for ax in [ax1, ax2]:
            ax.plot(pillar_x, pillar_y, 'k-', linewidth=2, label='柱边界')
            ax.legend()
        
        plt.tight_layout()
        plt.savefig(f'simplified_{plane}_field.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_3d_structure(self):
        """绘制3D结构图"""
        fig = plt.figure(figsize=(10, 8))
        ax = fig.add_subplot(111, projection='3d')
        
        # 绘制柱体
        x = [-self.pillar_width/2, self.pillar_width/2, self.pillar_width/2, -self.pillar_width/2, 
             -self.pillar_width/2, self.pillar_width/2, self.pillar_width/2, -self.pillar_width/2]
        y = [-self.pillar_width/2, -self.pillar_width/2, self.pillar_width/2, self.pillar_width/2,
             -self.pillar_width/2, -self.pillar_width/2, self.pillar_width/2, self.pillar_width/2]
        z = [-self.pillar_height/2, -self.pillar_height/2, -self.pillar_height/2, -self.pillar_height/2,
             self.pillar_height/2, self.pillar_height/2, self.pillar_height/2, self.pillar_height/2]
        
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
        ax.set_xlim([-self.lattice_constant/2*1e9, self.lattice_constant/2*1e9])
        ax.set_ylim([-self.lattice_constant/2*1e9, self.lattice_constant/2*1e9])
        ax.set_zlim([-self.lattice_constant/2*1e9, self.lattice_constant/2*1e9])
        
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('simplified_3d_structure.png', dpi=300, bbox_inches='tight')
        plt.show()

def main():
    """主函数"""
    print("简化版三维光子晶体仿真程序")
    print("="*50)
    
    # 创建仿真器
    simulator = PhotonicCrystalSimulator(
        lattice_constant=400e-9,  # 400nm
        pillar_width=200e-9,      # 200nm
        pillar_height=150e-9      # 150nm
    )
    
    # 创建结构
    print("\n创建光子晶体结构...")
    structure, x, y, z = simulator.create_structure(nx=32, ny=32, nz=32)
    print("✓ 结构创建完成")
    
    # 计算能带结构
    print("\n计算能带结构...")
    k_points = [np.array([0, 0, 0]),           # Γ点
                np.array([0.5, 0, 0]),         # X点
                np.array([0.5, 0.5, 0]),       # M点
                np.array([0, 0, 0]),           # Γ点
                np.array([0, 0, 0.5]),         # Z点
                np.array([0.5, 0, 0.5]),       # R点
                np.array([0.5, 0.5, 0.5]),     # A点
                np.array([0, 0, 0.5])]         # Z点
    
    frequencies = simulator.calculate_band_structure(structure, k_points)
    print("✓ 能带结构计算完成")
    
    # 绘制能带图
    print("\n绘制能带图...")
    simulator.plot_band_diagram(k_points, frequencies)
    print("✓ 能带图绘制完成")
    
    # 计算XY面场分布
    print("\n计算XY面场分布...")
    field_xy, coords_xy = simulator.calculate_field_distribution(
        structure, frequencies[0], plane='xy'
    )
    simulator.plot_field_distribution(field_xy, coords_xy, plane='xy', 
                                    title='XY面场分布 (z=0)')
    print("✓ XY面场分布计算完成")
    
    # 计算XZ面场分布
    print("\n计算XZ面场分布...")
    field_xz, coords_xz = simulator.calculate_field_distribution(
        structure, frequencies[0], plane='xz'
    )
    simulator.plot_field_distribution(field_xz, coords_xz, plane='xz', 
                                    title='XZ面场分布 (y=0)')
    print("✓ XZ面场分布计算完成")
    
    # 绘制3D结构
    print("\n绘制3D结构图...")
    simulator.plot_3d_structure()
    print("✓ 3D结构图绘制完成")
    
    print("\n" + "="*50)
    print("所有仿真计算完成！")
    print("生成的文件:")
    print("- simplified_band_diagram.png - 能带图")
    print("- simplified_xy_field.png - XY面场分布")
    print("- simplified_xz_field.png - XZ面场分布")
    print("- simplified_3d_structure.png - 3D结构图")
    print("="*50)

if __name__ == "__main__":
    main()