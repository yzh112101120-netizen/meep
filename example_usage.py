#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
三维光子晶体仿真使用示例
======================

本脚本展示如何使用光子晶体仿真代码进行不同参数的计算
"""

import numpy as np
import matplotlib.pyplot as plt
from photonic_crystal_demo import PhotonicCrystalDemo
import os

def example_1_basic_simulation():
    """示例1: 基础仿真 - 默认参数"""
    print("="*60)
    print("示例1: 基础仿真 (默认参数)")
    print("晶格常数: 400nm, 柱尺寸: 100×100×50nm, 材料: Al")
    print("="*60)
    
    # 创建仿真对象
    demo = PhotonicCrystalDemo()
    
    # 运行完整演示
    demo.run_full_demo()
    
    return demo

def example_2_parameter_study():
    """示例2: 参数研究 - 不同柱尺寸"""
    print("\n" + "="*60)
    print("示例2: 参数研究 - 不同柱尺寸的影响")
    print("="*60)
    
    # 测试不同的柱宽度
    rod_widths = [0.08, 0.10, 0.12, 0.15]  # 80, 100, 120, 150 nm
    gap_results = []
    
    for i, width in enumerate(rod_widths):
        print(f"\n计算柱宽度 = {width*1000:.0f} nm...")
        
        # 创建仿真对象
        demo = PhotonicCrystalDemo()
        
        # 修改参数
        demo.rod_width = width
        demo.output_dir = f"results_width_{width*1000:.0f}nm"
        
        # 创建输出目录
        if not os.path.exists(demo.output_dir):
            os.makedirs(demo.output_dir)
        
        # 运行计算
        demo.create_structure_3d()
        demo.calculate_theoretical_bands()
        
        # 分析第一个带隙
        demo.find_and_mark_gaps()
        if hasattr(demo, 'band_gaps') and demo.band_gaps:
            first_gap = demo.band_gaps[0]
            gap_results.append({
                'width': width,
                'gap_center': first_gap['center'],
                'gap_width': first_gap['width'],
                'gap_ratio': first_gap['ratio']
            })
            print(f"  第一带隙: 中心频率 = {first_gap['center']:.3f}, 宽度 = {first_gap['width']:.3f}")
        else:
            gap_results.append({
                'width': width,
                'gap_center': 0,
                'gap_width': 0,
                'gap_ratio': 0
            })
            print(f"  未发现带隙")
    
    # 绘制参数研究结果
    plot_parameter_study(gap_results)
    
    return gap_results

def plot_parameter_study(results):
    """绘制参数研究结果"""
    widths = [r['width']*1000 for r in results]  # 转换为nm
    gap_centers = [r['gap_center'] for r in results]
    gap_widths = [r['gap_width'] for r in results]
    gap_ratios = [r['gap_ratio'] for r in results]
    
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(18, 5))
    
    # 带隙中心频率
    ax1.plot(widths, gap_centers, 'bo-', linewidth=2, markersize=8)
    ax1.set_xlabel('Rod Width (nm)')
    ax1.set_ylabel('Gap Center Frequency (c/a)')
    ax1.set_title('Gap Center vs Rod Width')
    ax1.grid(True, alpha=0.3)
    
    # 带隙宽度
    ax2.plot(widths, gap_widths, 'ro-', linewidth=2, markersize=8)
    ax2.set_xlabel('Rod Width (nm)')
    ax2.set_ylabel('Gap Width (c/a)')
    ax2.set_title('Gap Width vs Rod Width')
    ax2.grid(True, alpha=0.3)
    
    # 相对带隙宽度
    ax3.plot(widths, gap_ratios, 'go-', linewidth=2, markersize=8)
    ax3.set_xlabel('Rod Width (nm)')
    ax3.set_ylabel('Gap Ratio (%)')
    ax3.set_title('Gap Ratio vs Rod Width')
    ax3.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('parameter_study_results.png', dpi=300, bbox_inches='tight')
    print("\n✓ 参数研究结果已保存: parameter_study_results.png")
    plt.show()

def example_3_material_comparison():
    """示例3: 材料对比 - Al vs Ag"""
    print("\n" + "="*60)
    print("示例3: 材料对比 - 铝 vs 银")
    print("="*60)
    
    materials = {
        'Al': {'eps_real': -16.0, 'eps_imag': 1.2},
        'Ag': {'eps_real': -12.0, 'eps_imag': 0.5}  # 银在600nm的近似值
    }
    
    material_results = {}
    
    for mat_name, mat_props in materials.items():
        print(f"\n计算材料: {mat_name}")
        print(f"介电常数: {mat_props['eps_real']:.1f} + {mat_props['eps_imag']:.1f}j")
        
        # 创建仿真对象
        demo = PhotonicCrystalDemo()
        
        # 修改材料参数
        demo.eps_al_real = mat_props['eps_real']
        demo.eps_al_imag = mat_props['eps_imag']
        demo.output_dir = f"results_material_{mat_name}"
        
        # 创建输出目录
        if not os.path.exists(demo.output_dir):
            os.makedirs(demo.output_dir)
        
        # 运行计算
        demo.create_structure_3d()
        demo.calculate_theoretical_bands()
        demo.plot_band_structure()
        
        # 保存结果
        material_results[mat_name] = {
            'frequencies': demo.frequencies_theory,
            'k_points': demo.k_points_theory
        }
    
    print("\n✓ 材料对比计算完成")
    return material_results

def example_4_convergence_test():
    """示例4: 收敛性测试 - 不同网格分辨率"""
    print("\n" + "="*60)
    print("示例4: 收敛性测试 - 网格分辨率影响")
    print("="*60)
    
    resolutions = [(32, 32, 16), (48, 48, 24), (64, 64, 32), (96, 96, 48)]
    
    convergence_results = []
    
    for nx, ny, nz in resolutions:
        print(f"\n测试网格: {nx}×{ny}×{nz}")
        
        # 创建仿真对象
        demo = PhotonicCrystalDemo()
        
        # 修改网格参数
        demo.nx, demo.ny, demo.nz = nx, ny, nz
        demo.output_dir = f"results_grid_{nx}x{ny}x{nz}"
        
        # 创建输出目录
        if not os.path.exists(demo.output_dir):
            os.makedirs(demo.output_dir)
        
        # 运行计算 (仅结构和能带)
        demo.create_structure_3d()
        demo.calculate_theoretical_bands()
        
        # 记录第一个能带在Γ点的频率作为收敛性指标
        gamma_freq = demo.frequencies_theory[0, 0]  # Γ点，第一能带
        
        convergence_results.append({
            'resolution': f"{nx}×{ny}×{nz}",
            'total_points': nx * ny * nz,
            'gamma_frequency': gamma_freq
        })
        
        print(f"  Γ点第一能带频率: {gamma_freq:.6f}")
    
    # 分析收敛性
    analyze_convergence(convergence_results)
    
    return convergence_results

def analyze_convergence(results):
    """分析收敛性结果"""
    total_points = [r['total_points'] for r in results]
    frequencies = [r['gamma_frequency'] for r in results]
    
    plt.figure(figsize=(10, 6))
    plt.semilogx(total_points, frequencies, 'bo-', linewidth=2, markersize=8)
    plt.xlabel('Total Grid Points')
    plt.ylabel('Γ-point Frequency (c/a)')
    plt.title('Convergence Test: Frequency vs Grid Resolution')
    plt.grid(True, alpha=0.3)
    
    # 标记每个点
    for i, (points, freq) in enumerate(zip(total_points, frequencies)):
        plt.annotate(results[i]['resolution'], 
                    (points, freq), 
                    textcoords="offset points", 
                    xytext=(0,10), 
                    ha='center')
    
    plt.tight_layout()
    plt.savefig('convergence_test_results.png', dpi=300, bbox_inches='tight')
    print("\n✓ 收敛性测试结果已保存: convergence_test_results.png")
    plt.show()
    
    # 计算相对误差
    if len(frequencies) > 1:
        ref_freq = frequencies[-1]  # 使用最高分辨率作为参考
        print("\n收敛性分析:")
        for i, result in enumerate(results):
            rel_error = abs(result['gamma_frequency'] - ref_freq) / ref_freq * 100
            print(f"  {result['resolution']}: 相对误差 = {rel_error:.3f}%")

def main():
    """主函数 - 运行所有示例"""
    print("三维光子晶体仿真使用示例")
    print("包含多种参数研究和对比分析")
    
    # 设置matplotlib后端 (避免显示窗口)
    import matplotlib
    matplotlib.use('Agg')
    
    try:
        # 示例1: 基础仿真
        demo1 = example_1_basic_simulation()
        
        # 示例2: 参数研究
        gap_results = example_2_parameter_study()
        
        # 示例3: 材料对比
        material_results = example_3_material_comparison()
        
        # 示例4: 收敛性测试
        convergence_results = example_4_convergence_test()
        
        print("\n" + "="*60)
        print("所有示例计算完成！")
        print("="*60)
        print("生成的文件:")
        print("- photonic_crystal_demo_results/: 基础仿真结果")
        print("- results_width_*nm/: 不同柱宽度的结果")
        print("- results_material_*/: 不同材料的结果")
        print("- results_grid_*/: 不同网格分辨率的结果")
        print("- parameter_study_results.png: 参数研究图")
        print("- convergence_test_results.png: 收敛性测试图")
        
    except Exception as e:
        print(f"\n❌ 示例运行出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()