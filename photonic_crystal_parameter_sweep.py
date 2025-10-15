#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
三维光子晶体参数扫描代码
===========================

本代码实现了三维四方点阵光子晶体的参数扫描分析
扫描参数：
- 柱子边长：100nm, 150nm, 200nm, 250nm, 300nm
- 柱子高度：50nm, 100nm, 150nm, 200nm
- 材料对比：铝(Al) vs 银(Ag)

通过参数扫描分析结构参数对光子带隙的影响

作者：MPB光子晶体仿真
日期：2025-10-15
"""

from __future__ import division
import numpy as np
import matplotlib.pyplot as plt
import meep as mp
from meep import mpb
from meep.materials import Al, Ag     # 导入铝和银材料属性
import os
from datetime import datetime

# 设置中文字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class PhotonicCrystalSweep:
    """光子晶体参数扫描类"""
    
    def __init__(self, lattice_constant=0.4):
        """
        初始化参数扫描
        
        参数:
        - lattice_constant: 点阵常数 (μm)，固定为400nm
        """
        self.a = lattice_constant
        
        # 定义扫描参数范围
        self.rod_widths = [0.1, 0.15, 0.2, 0.25, 0.3]  # 100-300nm
        self.rod_heights = [0.05, 0.1, 0.15, 0.2]      # 50-200nm
        self.materials = {'Al': Al, 'Ag': Ag}
        
        # 存储结果的字典
        self.results = {}
        
        print("光子晶体参数扫描初始化完成")
        print(f"点阵常数: {self.a*1000:.0f} nm")
        print(f"柱子边长范围: {[w*1000 for w in self.rod_widths]} nm")
        print(f"柱子高度范围: {[h*1000 for h in self.rod_heights]} nm")
        print(f"材料: {list(self.materials.keys())}")
        
    def create_geometry(self, rod_width, rod_height, material):
        """
        创建特定参数的几何结构
        
        参数:
        - rod_width: 柱子边长 (μm)
        - rod_height: 柱子高度 (μm) 
        - material: 材料属性
        
        返回:
        - geometry_lattice: 几何晶格
        - geometry: 几何对象列表
        """
        
        # 定义单胞尺寸
        geometry_lattice = mp.Lattice(size=mp.Vector3(self.a, self.a, rod_height*2))
        
        # 创建正方形柱子
        rod = mp.Block(
            size=mp.Vector3(rod_width, rod_width, rod_height),
            center=mp.Vector3(0, 0, 0),
            material=material
        )
        
        geometry = [rod]
        
        return geometry_lattice, geometry
        
    def calculate_bands_single(self, rod_width, rod_height, material_name, num_bands=6, resolution=24):
        """
        计算单个参数组合的能带
        
        参数:
        - rod_width: 柱子边长 (μm)
        - rod_height: 柱子高度 (μm)
        - material_name: 材料名称 ('Al' 或 'Ag')
        - num_bands: 计算的能带数量
        - resolution: 网格分辨率
        
        返回:
        - freqs: 频率数组
        - band_gap: 带隙信息
        """
        
        material = self.materials[material_name]
        
        # 创建几何结构
        geometry_lattice, geometry = self.create_geometry(rod_width, rod_height, material)
        
        # 设置k点 (简化的路径用于快速扫描)
        k_points = [
            mp.Vector3(0, 0, 0),        # Γ点
            mp.Vector3(0.5, 0, 0),      # X点  
            mp.Vector3(0.5, 0.5, 0),    # M点
            mp.Vector3(0, 0, 0),        # 回到Γ点
        ]
        
        # 创建ModeSolver
        ms = mpb.ModeSolver(
            geometry_lattice=geometry_lattice,
            geometry=geometry,
            k_points=mp.interpolate(5, k_points),  # 较少的插值点以加快计算
            resolution=resolution,
            num_bands=num_bands,
            default_material=mp.Medium(epsilon=1.0)
        )
        
        # 运行计算
        freqs = ms.run_te_tm()
        
        # 分析带隙
        freqs_array = np.array(freqs)
        band_gaps = []
        
        for i in range(len(freqs_array[0])-1):
            # 计算第i和i+1能带之间的带隙
            upper_band_min = np.min(freqs_array[:, i+1])
            lower_band_max = np.max(freqs_array[:, i])
            
            if upper_band_min > lower_band_max:
                gap_size = upper_band_min - lower_band_max
                gap_center = (upper_band_min + lower_band_max) / 2
                gap_ratio = gap_size / gap_center  # 相对带隙宽度
                
                band_gaps.append({
                    'gap_index': i,
                    'gap_size': gap_size,
                    'gap_center': gap_center,
                    'gap_ratio': gap_ratio,
                    'lower_freq': lower_band_max,
                    'upper_freq': upper_band_min
                })
        
        return freqs_array, band_gaps
        
    def run_parameter_sweep(self):
        """运行完整的参数扫描"""
        
        print("\n开始参数扫描...")
        total_calculations = len(self.rod_widths) * len(self.rod_heights) * len(self.materials)
        current_calc = 0
        
        for material_name in self.materials.keys():
            self.results[material_name] = {}
            
            for rod_width in self.rod_widths:
                self.results[material_name][rod_width] = {}
                
                for rod_height in self.rod_heights:
                    current_calc += 1
                    
                    print(f"计算 {current_calc}/{total_calculations}: "
                          f"{material_name}, 边长={rod_width*1000:.0f}nm, "
                          f"高度={rod_height*1000:.0f}nm")
                    
                    try:
                        freqs, band_gaps = self.calculate_bands_single(
                            rod_width, rod_height, material_name
                        )
                        
                        # 计算填充率
                        filling_fraction = (rod_width**2) / (self.a**2)
                        
                        # 存储结果
                        self.results[material_name][rod_width][rod_height] = {
                            'frequencies': freqs,
                            'band_gaps': band_gaps,
                            'filling_fraction': filling_fraction,
                            'rod_width_nm': rod_width * 1000,
                            'rod_height_nm': rod_height * 1000
                        }
                        
                        # 输出主要带隙信息
                        if band_gaps:
                            main_gap = max(band_gaps, key=lambda x: x['gap_ratio'])
                            print(f"  -> 最大带隙: {main_gap['gap_ratio']:.3f} "
                                  f"(中心频率: {main_gap['gap_center']:.4f})")
                        else:
                            print(f"  -> 无带隙")
                            
                    except Exception as e:
                        print(f"  -> 计算失败: {e}")
                        self.results[material_name][rod_width][rod_height] = None
        
        print("参数扫描完成!")
        
    def plot_bandgap_vs_width(self, save_path="bandgap_vs_width.png"):
        """
        绘制带隙随柱子边长的变化
        
        参数:
        - save_path: 保存路径
        """
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        axes = axes.flatten()
        
        colors = {'Al': 'blue', 'Ag': 'red'}
        markers = {0.05: 'o', 0.1: 's', 0.15: '^', 0.2: 'D'}
        
        plot_idx = 0
        
        for material_name in self.materials.keys():
            # 带隙大小 vs 边长
            ax = axes[plot_idx]
            
            for rod_height in self.rod_heights:
                widths = []
                gap_ratios = []
                gap_centers = []
                
                for rod_width in self.rod_widths:
                    result = self.results[material_name][rod_width][rod_height]
                    if result and result['band_gaps']:
                        # 选择最大的带隙
                        main_gap = max(result['band_gaps'], key=lambda x: x['gap_ratio'])
                        widths.append(rod_width * 1000)
                        gap_ratios.append(main_gap['gap_ratio'])
                        gap_centers.append(main_gap['gap_center'])
                
                if widths:
                    ax.plot(widths, gap_ratios, 
                           color=colors[material_name], 
                           marker=markers[rod_height],
                           linewidth=2, markersize=8,
                           label=f'h={rod_height*1000:.0f}nm')
            
            ax.set_xlabel('柱子边长 (nm)', fontsize=12)
            ax.set_ylabel('相对带隙宽度', fontsize=12)
            ax.set_title(f'{material_name}材料 - 带隙vs边长', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.legend()
            
            plot_idx += 1
            
            # 带隙中心频率 vs 边长
            ax = axes[plot_idx]
            
            for rod_height in self.rod_heights:
                widths = []
                gap_centers = []
                
                for rod_width in self.rod_widths:
                    result = self.results[material_name][rod_width][rod_height]
                    if result and result['band_gaps']:
                        main_gap = max(result['band_gaps'], key=lambda x: x['gap_ratio'])
                        widths.append(rod_width * 1000)
                        gap_centers.append(main_gap['gap_center'])
                
                if widths:
                    # 转换为波长
                    c = 0.3  # μm/fs
                    wavelengths = (c / np.array(gap_centers)) * 1000  # nm
                    
                    ax.plot(widths, wavelengths, 
                           color=colors[material_name], 
                           marker=markers[rod_height],
                           linewidth=2, markersize=8,
                           label=f'h={rod_height*1000:.0f}nm')
            
            ax.set_xlabel('柱子边长 (nm)', fontsize=12)
            ax.set_ylabel('带隙中心波长 (nm)', fontsize=12)
            ax.set_title(f'{material_name}材料 - 带隙波长vs边长', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.legend()
            
            plot_idx += 1
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"带隙分析图已保存至: {save_path}")
        
    def plot_bandgap_vs_height(self, save_path="bandgap_vs_height.png"):
        """
        绘制带隙随柱子高度的变化
        
        参数:
        - save_path: 保存路径
        """
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        axes = axes.flatten()
        
        colors = {'Al': 'blue', 'Ag': 'red'}
        markers = {0.1: 'o', 0.15: 's', 0.2: '^', 0.25: 'D', 0.3: 'v'}
        
        plot_idx = 0
        
        for material_name in self.materials.keys():
            # 带隙大小 vs 高度
            ax = axes[plot_idx]
            
            for rod_width in self.rod_widths:
                heights = []
                gap_ratios = []
                
                for rod_height in self.rod_heights:
                    result = self.results[material_name][rod_width][rod_height]
                    if result and result['band_gaps']:
                        main_gap = max(result['band_gaps'], key=lambda x: x['gap_ratio'])
                        heights.append(rod_height * 1000)
                        gap_ratios.append(main_gap['gap_ratio'])
                
                if heights:
                    ax.plot(heights, gap_ratios, 
                           color=colors[material_name], 
                           marker=markers[rod_width],
                           linewidth=2, markersize=8,
                           label=f'w={rod_width*1000:.0f}nm')
            
            ax.set_xlabel('柱子高度 (nm)', fontsize=12)
            ax.set_ylabel('相对带隙宽度', fontsize=12)
            ax.set_title(f'{material_name}材料 - 带隙vs高度', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.legend()
            
            plot_idx += 1
            
            # 填充率 vs 带隙
            ax = axes[plot_idx]
            
            filling_fractions = []
            gap_ratios = []
            colors_scatter = []
            
            for rod_width in self.rod_widths:
                for rod_height in self.rod_heights:
                    result = self.results[material_name][rod_width][rod_height]
                    if result and result['band_gaps']:
                        main_gap = max(result['band_gaps'], key=lambda x: x['gap_ratio'])
                        filling_fractions.append(result['filling_fraction'])
                        gap_ratios.append(main_gap['gap_ratio'])
                        colors_scatter.append(rod_height * 1000)  # 用高度作为颜色
            
            if filling_fractions:
                scatter = ax.scatter(filling_fractions, gap_ratios, 
                                   c=colors_scatter, cmap='viridis',
                                   s=100, alpha=0.7, edgecolors='black')
                plt.colorbar(scatter, ax=ax, label='柱子高度 (nm)')
            
            ax.set_xlabel('填充率', fontsize=12)
            ax.set_ylabel('相对带隙宽度', fontsize=12)
            ax.set_title(f'{material_name}材料 - 带隙vs填充率', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            
            plot_idx += 1
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"带隙高度分析图已保存至: {save_path}")
        
    def plot_material_comparison(self, save_path="material_comparison.png"):
        """
        绘制不同材料的对比图
        
        参数:
        - save_path: 保存路径
        """
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # 选择中等尺寸进行对比 (200nm边长, 100nm高度)
        rod_width_compare = 0.2
        rod_height_compare = 0.1
        
        # 子图1: 能带对比
        ax1 = axes[0, 0]
        
        for material_name in self.materials.keys():
            result = self.results[material_name][rod_width_compare][rod_height_compare]
            if result:
                freqs = result['frequencies']
                k_coords = np.linspace(0, 3, len(freqs))  # 简化的k点坐标
                
                colors = {'Al': 'blue', 'Ag': 'red'}
                
                for band in range(len(freqs[0])):
                    ax1.plot(k_coords, freqs[:, band], 
                            color=colors[material_name], 
                            linewidth=2, alpha=0.7,
                            label=material_name if band == 0 else "")
        
        ax1.set_xlabel('波矢', fontsize=12)
        ax1.set_ylabel('归一化频率', fontsize=12)
        ax1.set_title(f'能带对比 (边长{rod_width_compare*1000:.0f}nm, 高度{rod_height_compare*1000:.0f}nm)', 
                     fontsize=14, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        
        # 子图2: 最大带隙对比 (不同尺寸)
        ax2 = axes[0, 1]
        
        width_labels = [f'{w*1000:.0f}' for w in self.rod_widths]
        al_gaps = []
        ag_gaps = []
        
        for rod_width in self.rod_widths:
            # Al材料
            result_al = self.results['Al'][rod_width][rod_height_compare]
            if result_al and result_al['band_gaps']:
                main_gap = max(result_al['band_gaps'], key=lambda x: x['gap_ratio'])
                al_gaps.append(main_gap['gap_ratio'])
            else:
                al_gaps.append(0)
                
            # Ag材料  
            result_ag = self.results['Ag'][rod_width][rod_height_compare]
            if result_ag and result_ag['band_gaps']:
                main_gap = max(result_ag['band_gaps'], key=lambda x: x['gap_ratio'])
                ag_gaps.append(main_gap['gap_ratio'])
            else:
                ag_gaps.append(0)
        
        x = np.arange(len(width_labels))
        width = 0.35
        
        ax2.bar(x - width/2, al_gaps, width, label='Al', color='blue', alpha=0.7)
        ax2.bar(x + width/2, ag_gaps, width, label='Ag', color='red', alpha=0.7)
        
        ax2.set_xlabel('柱子边长 (nm)', fontsize=12)
        ax2.set_ylabel('相对带隙宽度', fontsize=12)
        ax2.set_title(f'材料对比 - 带隙宽度 (高度{rod_height_compare*1000:.0f}nm)', 
                     fontsize=14, fontweight='bold')
        ax2.set_xticks(x)
        ax2.set_xticklabels(width_labels)
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 子图3: 带隙中心频率对比
        ax3 = axes[1, 0]
        
        al_centers = []
        ag_centers = []
        
        for rod_width in self.rod_widths:
            # Al材料
            result_al = self.results['Al'][rod_width][rod_height_compare]
            if result_al and result_al['band_gaps']:
                main_gap = max(result_al['band_gaps'], key=lambda x: x['gap_ratio'])
                # 转换为波长
                c = 0.3
                wavelength = (c / main_gap['gap_center']) * 1000
                al_centers.append(wavelength)
            else:
                al_centers.append(0)
                
            # Ag材料
            result_ag = self.results['Ag'][rod_width][rod_height_compare]  
            if result_ag and result_ag['band_gaps']:
                main_gap = max(result_ag['band_gaps'], key=lambda x: x['gap_ratio'])
                wavelength = (c / main_gap['gap_center']) * 1000
                ag_centers.append(wavelength)
            else:
                ag_centers.append(0)
        
        ax3.bar(x - width/2, al_centers, width, label='Al', color='blue', alpha=0.7)
        ax3.bar(x + width/2, ag_centers, width, label='Ag', color='red', alpha=0.7)
        
        ax3.set_xlabel('柱子边长 (nm)', fontsize=12)
        ax3.set_ylabel('带隙中心波长 (nm)', fontsize=12)
        ax3.set_title('材料对比 - 带隙中心波长', fontsize=14, fontweight='bold')
        ax3.set_xticks(x)
        ax3.set_xticklabels(width_labels)
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        # 子图4: 优化参数热图
        ax4 = axes[1, 1]
        
        # 创建Al材料的带隙热图
        gap_matrix = np.zeros((len(self.rod_heights), len(self.rod_widths)))
        
        for i, rod_height in enumerate(self.rod_heights):
            for j, rod_width in enumerate(self.rod_widths):
                result = self.results['Al'][rod_width][rod_height]
                if result and result['band_gaps']:
                    main_gap = max(result['band_gaps'], key=lambda x: x['gap_ratio'])
                    gap_matrix[i, j] = main_gap['gap_ratio']
        
        im = ax4.imshow(gap_matrix, cmap='hot', aspect='auto', origin='lower')
        
        # 设置坐标轴标签
        ax4.set_xticks(range(len(self.rod_widths)))
        ax4.set_xticklabels([f'{w*1000:.0f}' for w in self.rod_widths])
        ax4.set_yticks(range(len(self.rod_heights)))
        ax4.set_yticklabels([f'{h*1000:.0f}' for h in self.rod_heights])
        
        ax4.set_xlabel('柱子边长 (nm)', fontsize=12)
        ax4.set_ylabel('柱子高度 (nm)', fontsize=12)
        ax4.set_title('Al材料带隙优化热图', fontsize=14, fontweight='bold')
        
        # 添加颜色条
        cbar = plt.colorbar(im, ax=ax4)
        cbar.set_label('相对带隙宽度', fontsize=12)
        
        # 添加数值标注
        for i in range(len(self.rod_heights)):
            for j in range(len(self.rod_widths)):
                if gap_matrix[i, j] > 0:
                    ax4.text(j, i, f'{gap_matrix[i, j]:.3f}', 
                            ha='center', va='center', color='white', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"材料对比图已保存至: {save_path}")
        
    def save_results_summary(self, save_path="sweep_results_summary.txt"):
        """
        保存参数扫描结果摘要
        
        参数:
        - save_path: 保存路径
        """
        
        with open(save_path, 'w', encoding='utf-8') as f:
            f.write("三维光子晶体参数扫描结果摘要\n")
            f.write("="*50 + "\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"点阵常数: {self.a*1000:.0f} nm\n")
            f.write(f"扫描参数:\n")
            f.write(f"  柱子边长: {[w*1000 for w in self.rod_widths]} nm\n")
            f.write(f"  柱子高度: {[h*1000 for h in self.rod_heights]} nm\n")
            f.write(f"  材料: {list(self.materials.keys())}\n\n")
            
            for material_name in self.materials.keys():
                f.write(f"\n{material_name}材料结果:\n")
                f.write("-" * 30 + "\n")
                
                best_gap = 0
                best_params = None
                
                for rod_width in self.rod_widths:
                    for rod_height in self.rod_heights:
                        result = self.results[material_name][rod_width][rod_height]
                        if result and result['band_gaps']:
                            main_gap = max(result['band_gaps'], key=lambda x: x['gap_ratio'])
                            
                            f.write(f"边长{rod_width*1000:.0f}nm, 高度{rod_height*1000:.0f}nm: ")
                            f.write(f"带隙{main_gap['gap_ratio']:.4f}, ")
                            
                            # 计算波长
                            c = 0.3
                            wavelength = (c / main_gap['gap_center']) * 1000
                            f.write(f"中心波长{wavelength:.0f}nm, ")
                            f.write(f"填充率{result['filling_fraction']:.3f}\n")
                            
                            # 记录最佳参数
                            if main_gap['gap_ratio'] > best_gap:
                                best_gap = main_gap['gap_ratio']
                                best_params = (rod_width, rod_height, main_gap, wavelength)
                        else:
                            f.write(f"边长{rod_width*1000:.0f}nm, 高度{rod_height*1000:.0f}nm: 无带隙\n")
                
                if best_params:
                    f.write(f"\n{material_name}最佳参数:\n")
                    f.write(f"  柱子边长: {best_params[0]*1000:.0f} nm\n")
                    f.write(f"  柱子高度: {best_params[1]*1000:.0f} nm\n")
                    f.write(f"  最大带隙: {best_params[2]['gap_ratio']:.4f}\n")
                    f.write(f"  中心波长: {best_params[3]:.0f} nm\n")
                    f.write(f"  填充率: {(best_params[0]**2)/(self.a**2):.3f}\n")
        
        print(f"结果摘要已保存至: {save_path}")

def main():
    """主函数 - 运行参数扫描"""
    
    print("="*60)
    print("三维光子晶体参数扫描程序")
    print("="*60)
    
    # 创建参数扫描对象
    sweep = PhotonicCrystalSweep(lattice_constant=0.4)
    
    # 运行参数扫描
    sweep.run_parameter_sweep()
    
    # 绘制分析图
    sweep.plot_bandgap_vs_width("bandgap_vs_width_analysis.png")
    sweep.plot_bandgap_vs_height("bandgap_vs_height_analysis.png") 
    sweep.plot_material_comparison("material_comparison_analysis.png")
    
    # 保存结果摘要
    sweep.save_results_summary("parameter_sweep_summary.txt")
    
    print("\n" + "="*60)
    print("参数扫描完成！生成的文件：")
    print("1. bandgap_vs_width_analysis.png - 带隙随边长变化分析")
    print("2. bandgap_vs_height_analysis.png - 带隙随高度变化分析")
    print("3. material_comparison_analysis.png - 材料对比分析")
    print("4. parameter_sweep_summary.txt - 结果摘要")
    print("="*60)

if __name__ == "__main__":
    main()