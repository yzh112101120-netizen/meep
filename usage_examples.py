#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
三维光子晶体仿真使用示例
========================

本文件提供了各种使用场景的详细示例代码，帮助用户快速上手和定制化使用。

包含示例：
1. 基础使用示例
2. 参数修改示例  
3. 材料对比示例
4. 特定波长设计示例
5. 批量分析示例
6. 自定义输出示例

作者：MPB光子晶体仿真
日期：2025-10-15
"""

from __future__ import division
import numpy as np
import matplotlib.pyplot as plt
import meep as mp
from meep import mpb
from meep.materials import Al, Ag
import os

# 导入我们的仿真类
from photonic_crystal_basic import PhotonicCrystal3D
from photonic_crystal_parameter_sweep import PhotonicCrystalSweep
from photonic_crystal_field_analysis import PhotonicCrystalFieldAnalysis

def example_1_basic_usage():
    """
    示例1: 基础使用
    演示最简单的使用方法
    """
    print("="*50)
    print("示例1: 基础使用")
    print("="*50)
    
    # 创建默认参数的光子晶体
    pc = PhotonicCrystal3D()
    
    # 设置几何结构
    pc.setup_geometry()
    pc.setup_k_points()
    
    # 运行计算
    freqs = pc.run_band_calculation(num_bands=6, resolution=24)
    
    # 生成图像
    pc.plot_band_diagram("example1_bands.png")
    pc.calculate_field_pattern(band_index=1)
    pc.plot_field_xy(band_index=1, save_path="example1_field_xy.png")
    pc.plot_field_xz(band_index=1, save_path="example1_field_xz.png")
    
    print("示例1完成，生成文件:")
    print("- example1_bands.png")
    print("- example1_field_xy.png") 
    print("- example1_field_xz.png")

def example_2_custom_parameters():
    """
    示例2: 自定义参数
    演示如何修改结构参数
    """
    print("\n" + "="*50)
    print("示例2: 自定义参数")
    print("="*50)
    
    # 创建自定义参数的光子晶体
    # 目标：设计1550nm通信波段的光子晶体
    pc = PhotonicCrystal3D(
        lattice_constant=0.93,   # 930nm，约为1550nm的0.6倍
        rod_width=0.47,          # 470nm，填充率约0.25
        rod_height=0.23,         # 230nm
        material=Al              # 铝材料
    )
    
    pc.setup_geometry()
    pc.setup_k_points()
    
    # 使用更高分辨率获得更精确结果
    freqs = pc.run_band_calculation(num_bands=8, resolution=32)
    
    pc.plot_band_diagram("example2_1550nm_bands.png")
    pc.calculate_field_pattern(band_index=2)  # 分析第二能带
    pc.plot_field_xy(band_index=2, save_path="example2_field_xy.png")
    pc.plot_field_xz(band_index=2, save_path="example2_field_xz.png")
    
    print("示例2完成，生成文件:")
    print("- example2_1550nm_bands.png")
    print("- example2_field_xy.png")
    print("- example2_field_xz.png")

def example_3_material_comparison():
    """
    示例3: 材料对比
    对比铝和银材料的性能差异
    """
    print("\n" + "="*50)
    print("示例3: 材料对比")
    print("="*50)
    
    materials = {'Al': Al, 'Ag': Ag}
    results = {}
    
    for mat_name, material in materials.items():
        print(f"计算{mat_name}材料...")
        
        pc = PhotonicCrystal3D(
            lattice_constant=0.4,
            rod_width=0.2,
            rod_height=0.1,
            material=material
        )
        
        pc.setup_geometry()
        pc.setup_k_points()
        
        freqs = pc.run_band_calculation(num_bands=6, resolution=28)
        results[mat_name] = freqs
        
        # 生成各自的能带图
        pc.plot_band_diagram(f"example3_{mat_name}_bands.png")
    
    # 创建对比图
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    colors = {'Al': 'blue', 'Ag': 'red'}
    
    for mat_name, freqs in results.items():
        freqs_array = np.array(freqs)
        k_coords = np.linspace(0, 4, len(freqs_array))
        
        for band in range(len(freqs_array[0])):
            ax1.plot(k_coords, freqs_array[:, band], 
                    color=colors[mat_name], linewidth=2, alpha=0.7,
                    label=mat_name if band == 0 else "")
    
    ax1.set_xlabel('波矢')
    ax1.set_ylabel('归一化频率')
    ax1.set_title('材料对比 - 能带图')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 计算并对比带隙
    gap_data = {}
    for mat_name, freqs in results.items():
        freqs_array = np.array(freqs)
        if len(freqs_array[0]) > 1:
            gap = np.min(freqs_array[:, 1]) - np.max(freqs_array[:, 0])
            if gap > 0:
                gap_center = (np.min(freqs_array[:, 1]) + np.max(freqs_array[:, 0])) / 2
                gap_ratio = gap / gap_center
                gap_data[mat_name] = {'gap': gap, 'ratio': gap_ratio, 'center': gap_center}
    
    if gap_data:
        materials_list = list(gap_data.keys())
        gap_ratios = [gap_data[mat]['ratio'] for mat in materials_list]
        
        ax2.bar(materials_list, gap_ratios, color=[colors[mat] for mat in materials_list], alpha=0.7)
        ax2.set_ylabel('相对带隙宽度')
        ax2.set_title('材料对比 - 带隙宽度')
        ax2.grid(True, alpha=0.3)
        
        # 添加数值标注
        for i, (mat, ratio) in enumerate(zip(materials_list, gap_ratios)):
            ax2.text(i, ratio + 0.001, f'{ratio:.4f}', ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig("example3_material_comparison.png", dpi=300, bbox_inches='tight')
    plt.show()
    
    print("示例3完成，生成文件:")
    print("- example3_Al_bands.png")
    print("- example3_Ag_bands.png")
    print("- example3_material_comparison.png")

def example_4_wavelength_design():
    """
    示例4: 特定波长设计
    设计针对特定波长的光子晶体
    """
    print("\n" + "="*50)
    print("示例4: 特定波长设计")
    print("="*50)
    
    # 目标波长列表 (nm)
    target_wavelengths = [532, 633, 780, 1310, 1550]  # 常见激光波长
    
    results_summary = []
    
    for target_wl in target_wavelengths:
        print(f"设计目标波长: {target_wl} nm")
        
        # 根据经验公式估算点阵常数
        # 一般取 a ≈ 0.5-0.7 * λ_target
        estimated_a = 0.6 * target_wl / 1000  # 转换为μm
        
        # 设置合理的柱子尺寸
        rod_width = estimated_a * 0.5  # 填充率约0.25
        rod_height = estimated_a * 0.25
        
        pc = PhotonicCrystal3D(
            lattice_constant=estimated_a,
            rod_width=rod_width,
            rod_height=rod_height,
            material=Ag  # 使用银材料获得更好的性能
        )
        
        pc.setup_geometry()
        pc.setup_k_points()
        
        freqs = pc.run_band_calculation(num_bands=6, resolution=24)
        
        # 分析结果
        freqs_array = np.array(freqs)
        c = 0.3  # μm/fs
        
        if len(freqs_array[0]) > 1:
            # 查找带隙
            gap = np.min(freqs_array[:, 1]) - np.max(freqs_array[:, 0])
            if gap > 0:
                gap_center_freq = (np.min(freqs_array[:, 1]) + np.max(freqs_array[:, 0])) / 2
                gap_center_wl = (c / gap_center_freq) * 1000  # 转换为nm
                gap_ratio = gap / gap_center_freq
                
                results_summary.append({
                    'target_wl': target_wl,
                    'lattice_a': estimated_a * 1000,  # nm
                    'rod_width': rod_width * 1000,    # nm
                    'actual_wl': gap_center_wl,
                    'gap_ratio': gap_ratio,
                    'error': abs(gap_center_wl - target_wl) / target_wl * 100  # %
                })
                
                print(f"  设计参数: a={estimated_a*1000:.0f}nm, w={rod_width*1000:.0f}nm")
                print(f"  实际带隙中心: {gap_center_wl:.0f}nm")
                print(f"  相对带隙宽度: {gap_ratio:.4f}")
                print(f"  误差: {abs(gap_center_wl - target_wl) / target_wl * 100:.1f}%")
            else:
                print(f"  警告: 未发现带隙")
                results_summary.append({
                    'target_wl': target_wl,
                    'lattice_a': estimated_a * 1000,
                    'rod_width': rod_width * 1000,
                    'actual_wl': 0,
                    'gap_ratio': 0,
                    'error': float('inf')
                })
        
        # 生成该波长的能带图
        pc.plot_band_diagram(f"example4_{target_wl}nm_bands.png")
    
    # 创建设计结果汇总图
    if results_summary:
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        
        target_wls = [r['target_wl'] for r in results_summary]
        actual_wls = [r['actual_wl'] for r in results_summary if r['actual_wl'] > 0]
        gap_ratios = [r['gap_ratio'] for r in results_summary if r['gap_ratio'] > 0]
        errors = [r['error'] for r in results_summary if r['error'] != float('inf')]
        
        # 目标vs实际波长
        if actual_wls:
            valid_targets = [r['target_wl'] for r in results_summary if r['actual_wl'] > 0]
            ax1.scatter(valid_targets, actual_wls, s=100, alpha=0.7, color='blue')
            ax1.plot([min(target_wls), max(target_wls)], [min(target_wls), max(target_wls)], 
                    'r--', alpha=0.5, label='理想线')
            ax1.set_xlabel('目标波长 (nm)')
            ax1.set_ylabel('实际波长 (nm)')
            ax1.set_title('设计精度')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
        
        # 带隙宽度
        if gap_ratios:
            valid_targets = [r['target_wl'] for r in results_summary if r['gap_ratio'] > 0]
            ax2.bar(range(len(valid_targets)), gap_ratios, alpha=0.7, color='green')
            ax2.set_xlabel('目标波长')
            ax2.set_ylabel('相对带隙宽度')
            ax2.set_title('带隙性能')
            ax2.set_xticks(range(len(valid_targets)))
            ax2.set_xticklabels([f'{wl}nm' for wl in valid_targets], rotation=45)
            ax2.grid(True, alpha=0.3)
        
        # 设计误差
        if errors:
            valid_targets = [r['target_wl'] for r in results_summary if r['error'] != float('inf')]
            ax3.bar(range(len(valid_targets)), errors, alpha=0.7, color='orange')
            ax3.set_xlabel('目标波长')
            ax3.set_ylabel('误差 (%)')
            ax3.set_title('设计误差')
            ax3.set_xticks(range(len(valid_targets)))
            ax3.set_xticklabels([f'{wl}nm' for wl in valid_targets], rotation=45)
            ax3.grid(True, alpha=0.3)
        
        # 结构参数
        lattice_as = [r['lattice_a'] for r in results_summary]
        rod_widths = [r['rod_width'] for r in results_summary]
        
        ax4.scatter(lattice_as, rod_widths, s=100, alpha=0.7, color='purple')
        for i, target_wl in enumerate(target_wls):
            ax4.annotate(f'{target_wl}nm', (lattice_as[i], rod_widths[i]), 
                        xytext=(5, 5), textcoords='offset points')
        ax4.set_xlabel('点阵常数 (nm)')
        ax4.set_ylabel('柱子边长 (nm)')
        ax4.set_title('结构参数分布')
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig("example4_wavelength_design_summary.png", dpi=300, bbox_inches='tight')
        plt.show()
    
    print("示例4完成，生成文件:")
    for target_wl in target_wavelengths:
        print(f"- example4_{target_wl}nm_bands.png")
    print("- example4_wavelength_design_summary.png")

def example_5_batch_analysis():
    """
    示例5: 批量分析
    演示如何进行批量参数分析
    """
    print("\n" + "="*50)
    print("示例5: 批量分析")
    print("="*50)
    
    # 定义要分析的参数组合
    parameter_sets = [
        {'name': '小尺寸高填充', 'a': 0.3, 'w': 0.2, 'h': 0.08, 'mat': Al},
        {'name': '中等尺寸', 'a': 0.4, 'w': 0.2, 'h': 0.1, 'mat': Al},
        {'name': '大尺寸低填充', 'a': 0.5, 'w': 0.2, 'h': 0.12, 'mat': Al},
        {'name': '银材料对比', 'a': 0.4, 'w': 0.2, 'h': 0.1, 'mat': Ag},
    ]
    
    batch_results = []
    
    for i, params in enumerate(parameter_sets):
        print(f"分析配置 {i+1}: {params['name']}")
        
        pc = PhotonicCrystal3D(
            lattice_constant=params['a'],
            rod_width=params['w'],
            rod_height=params['h'],
            material=params['mat']
        )
        
        pc.setup_geometry()
        pc.setup_k_points()
        
        freqs = pc.run_band_calculation(num_bands=6, resolution=24)
        
        # 分析结果
        freqs_array = np.array(freqs)
        filling_fraction = (params['w']**2) / (params['a']**2)
        
        result = {
            'name': params['name'],
            'parameters': params,
            'frequencies': freqs_array,
            'filling_fraction': filling_fraction
        }
        
        # 计算带隙信息
        if len(freqs_array[0]) > 1:
            gap = np.min(freqs_array[:, 1]) - np.max(freqs_array[:, 0])
            if gap > 0:
                gap_center = (np.min(freqs_array[:, 1]) + np.max(freqs_array[:, 0])) / 2
                gap_ratio = gap / gap_center
                
                # 转换为波长
                c = 0.3
                gap_wavelength = (c / gap_center) * 1000
                
                result['gap_info'] = {
                    'gap_size': gap,
                    'gap_ratio': gap_ratio,
                    'gap_center_freq': gap_center,
                    'gap_wavelength': gap_wavelength
                }
                
                print(f"  填充率: {filling_fraction:.3f}")
                print(f"  带隙比: {gap_ratio:.4f}")
                print(f"  中心波长: {gap_wavelength:.0f} nm")
            else:
                result['gap_info'] = None
                print(f"  无带隙")
        
        batch_results.append(result)
        
        # 生成单独的能带图
        pc.plot_band_diagram(f"example5_{i+1}_{params['name'].replace(' ', '_')}_bands.png")
    
    # 创建批量对比图
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
    
    # 能带对比
    colors = ['blue', 'red', 'green', 'orange']
    for i, result in enumerate(batch_results):
        freqs_array = result['frequencies']
        k_coords = np.linspace(0, 4, len(freqs_array))
        
        for band in range(len(freqs_array[0])):
            ax1.plot(k_coords, freqs_array[:, band], 
                    color=colors[i], linewidth=2, alpha=0.7,
                    label=result['name'] if band == 0 else "")
    
    ax1.set_xlabel('波矢')
    ax1.set_ylabel('归一化频率')
    ax1.set_title('批量能带对比')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 带隙性能对比
    names = []
    gap_ratios = []
    gap_wavelengths = []
    
    for result in batch_results:
        names.append(result['name'])
        if result['gap_info']:
            gap_ratios.append(result['gap_info']['gap_ratio'])
            gap_wavelengths.append(result['gap_info']['gap_wavelength'])
        else:
            gap_ratios.append(0)
            gap_wavelengths.append(0)
    
    x_pos = np.arange(len(names))
    bars = ax2.bar(x_pos, gap_ratios, color=colors[:len(names)], alpha=0.7)
    ax2.set_xlabel('配置')
    ax2.set_ylabel('相对带隙宽度')
    ax2.set_title('带隙性能对比')
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(names, rotation=45, ha='right')
    ax2.grid(True, alpha=0.3)
    
    # 添加数值标注
    for i, (bar, ratio) in enumerate(zip(bars, gap_ratios)):
        if ratio > 0:
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.001, 
                    f'{ratio:.4f}', ha='center', va='bottom', fontsize=10)
    
    # 波长分布
    valid_wavelengths = [wl for wl in gap_wavelengths if wl > 0]
    valid_names = [names[i] for i, wl in enumerate(gap_wavelengths) if wl > 0]
    
    if valid_wavelengths:
        bars = ax3.bar(range(len(valid_names)), valid_wavelengths, 
                      color=[colors[names.index(name)] for name in valid_names], alpha=0.7)
        ax3.set_xlabel('配置')
        ax3.set_ylabel('带隙中心波长 (nm)')
        ax3.set_title('工作波长对比')
        ax3.set_xticks(range(len(valid_names)))
        ax3.set_xticklabels(valid_names, rotation=45, ha='right')
        ax3.grid(True, alpha=0.3)
        
        # 添加波长标注
        for i, (bar, wl) in enumerate(zip(bars, valid_wavelengths)):
            ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 10, 
                    f'{wl:.0f}nm', ha='center', va='bottom', fontsize=10)
    
    # 填充率vs带隙性能
    filling_fractions = [result['filling_fraction'] for result in batch_results]
    
    scatter_colors = [colors[i] for i in range(len(batch_results))]
    scatter = ax4.scatter(filling_fractions, gap_ratios, 
                         c=scatter_colors, s=100, alpha=0.7, edgecolors='black')
    
    for i, result in enumerate(batch_results):
        ax4.annotate(result['name'], 
                    (result['filling_fraction'], gap_ratios[i]),
                    xytext=(5, 5), textcoords='offset points', fontsize=9)
    
    ax4.set_xlabel('填充率')
    ax4.set_ylabel('相对带隙宽度')
    ax4.set_title('填充率vs带隙性能')
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig("example5_batch_analysis.png", dpi=300, bbox_inches='tight')
    plt.show()
    
    print("示例5完成，生成文件:")
    for i, params in enumerate(parameter_sets):
        print(f"- example5_{i+1}_{params['name'].replace(' ', '_')}_bands.png")
    print("- example5_batch_analysis.png")

def example_6_advanced_field_analysis():
    """
    示例6: 高级场分析
    演示详细的场分布分析功能
    """
    print("\n" + "="*50)
    print("示例6: 高级场分析")
    print("="*50)
    
    # 创建场分析对象
    field_analyzer = PhotonicCrystalFieldAnalysis(
        lattice_constant=0.4,
        rod_width=0.2,
        rod_height=0.1,
        material=Ag  # 使用银材料获得更强的场增强
    )
    
    field_analyzer.setup_geometry_and_solver()
    
    # 运行能带计算
    print("运行高分辨率能带计算...")
    freqs = field_analyzer.run_band_calculation()
    
    # 多能带场分布对比
    print("分析多能带场分布...")
    field_analyzer.plot_field_xy_detailed(
        band_indices=[1, 2, 3],
        k_point=mp.Vector3(0, 0, 0),
        save_path="example6_multiband_xy.png"
    )
    
    field_analyzer.plot_field_xz_detailed(
        band_indices=[1, 2, 3],
        k_point=mp.Vector3(0, 0, 0),
        save_path="example6_multiband_xz.png"
    )
    
    # 不同k点对比
    print("分析不同k点场分布...")
    field_analyzer.plot_kpoint_comparison(
        band_index=1,
        save_path="example6_kpoint_comparison.png"
    )
    
    # 场统计分析
    print("进行场统计分析...")
    statistics = field_analyzer.analyze_field_statistics(
        band_indices=[1, 2, 3, 4],
        k_point=mp.Vector3(0, 0, 0)
    )
    
    # 创建场演化动画
    print("创建场演化动画...")
    field_analyzer.create_field_animation(
        band_index=1,
        k_point=mp.Vector3(0.5, 0, 0),  # X点
        save_path="example6_field_animation.gif"
    )
    
    print("示例6完成，生成文件:")
    print("- example6_multiband_xy.png")
    print("- example6_multiband_xz.png")
    print("- example6_kpoint_comparison.png")
    print("- example6_field_animation.gif")
    print("- 控制台显示详细统计分析结果")

def run_all_examples():
    """运行所有示例"""
    print("开始运行所有使用示例...")
    print("注意：完整运行所有示例可能需要较长时间")
    
    try:
        example_1_basic_usage()
        example_2_custom_parameters()
        example_3_material_comparison()
        example_4_wavelength_design()
        example_5_batch_analysis()
        example_6_advanced_field_analysis()
        
        print("\n" + "="*60)
        print("所有示例运行完成！")
        print("请查看生成的图像文件了解详细结果。")
        print("="*60)
        
    except Exception as e:
        print(f"示例运行过程中出现错误: {e}")
        print("请检查MPB安装和依赖包是否正确。")

if __name__ == "__main__":
    # 可以选择运行特定示例或全部示例
    
    print("三维光子晶体仿真使用示例")
    print("请选择要运行的示例:")
    print("1 - 基础使用")
    print("2 - 自定义参数")
    print("3 - 材料对比")
    print("4 - 特定波长设计")
    print("5 - 批量分析")
    print("6 - 高级场分析")
    print("0 - 运行所有示例")
    
    try:
        choice = input("请输入选择 (0-6): ").strip()
        
        if choice == "1":
            example_1_basic_usage()
        elif choice == "2":
            example_2_custom_parameters()
        elif choice == "3":
            example_3_material_comparison()
        elif choice == "4":
            example_4_wavelength_design()
        elif choice == "5":
            example_5_batch_analysis()
        elif choice == "6":
            example_6_advanced_field_analysis()
        elif choice == "0":
            run_all_examples()
        else:
            print("无效选择，运行默认示例...")
            example_1_basic_usage()
            
    except KeyboardInterrupt:
        print("\n用户中断运行")
    except Exception as e:
        print(f"运行错误: {e}")
        print("如果遇到MPB相关错误，请检查MPB是否正确安装")