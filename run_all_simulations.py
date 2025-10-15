#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
三维光子晶体综合仿真运行脚本
一次性运行所有仿真计算：能带图、XY面场分布、XZ面场分布
"""

import os
import sys
import time
from datetime import datetime

def print_header(title):
    """打印标题头部"""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def print_progress(step, total, description):
    """打印进度信息"""
    print(f"\n步骤 {step}/{total}: {description}")
    print("-" * 40)

def main():
    """主函数"""
    print_header("三维光子晶体综合仿真程序")
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 检查必要的模块
    try:
        import numpy as np
        import matplotlib.pyplot as plt
        import meep as mp
        from meep import mpb
        from meep.materials import Al, Ag
        print("✓ 所有必要的模块已导入")
    except ImportError as e:
        print(f"✗ 模块导入失败: {e}")
        print("请确保已安装 meep, numpy, matplotlib")
        return
    
    # 设置中文字体支持
    plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    
    start_time = time.time()
    
    try:
        # 步骤1: 计算能带图
        print_progress(1, 3, "计算三维光子晶体能带图")
        from 3d_photonic_crystal_band_diagram import create_3d_photonic_crystal_band_diagram, analyze_band_gaps
        
        freqs, k_points = create_3d_photonic_crystal_band_diagram()
        analyze_band_gaps(freqs)
        print("✓ 能带图计算完成")
        
        # 步骤2: 计算XY面场分布
        print_progress(2, 3, "计算XY面场分布图")
        from 3d_photonic_crystal_xy_field import create_3d_photonic_crystal_xy_field
        
        E_field_xy, H_field_xy, freqs_xy = create_3d_photonic_crystal_xy_field()
        print("✓ XY面场分布计算完成")
        
        # 步骤3: 计算XZ面场分布
        print_progress(3, 3, "计算XZ面场分布图")
        from 3d_photonic_crystal_xz_field import create_3d_photonic_crystal_xz_field, create_3d_visualization
        
        E_field_xz, H_field_xz, freqs_xz = create_3d_photonic_crystal_xz_field()
        create_3d_visualization()
        print("✓ XZ面场分布计算完成")
        
        # 计算总时间
        total_time = time.time() - start_time
        
        # 生成结果摘要
        print_header("仿真结果摘要")
        print(f"总计算时间: {total_time:.2f} 秒")
        print(f"完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        print("\n生成的文件:")
        print("1. 3d_photonic_crystal_band_diagram.png - 能带图")
        print("2. 3d_photonic_crystal_xy_field.png - XY面场分布（多模式）")
        print("3. 3d_photonic_crystal_xy_field_detailed.png - XY面场分布（详细）")
        print("4. 3d_photonic_crystal_xz_field.png - XZ面场分布（多模式）")
        print("5. 3d_photonic_crystal_xz_field_detailed.png - XZ面场分布（详细）")
        print("6. 3d_photonic_crystal_structure.png - 三维结构示意图")
        
        print("\n仿真参数:")
        print("- 晶格常数: 400 nm")
        print("- 柱尺寸: 200×200×150 nm³")
        print("- 材料: 铝 (Al)")
        print("- 分辨率: 32")
        print("- 计算能带数: 4-8")
        
        print("\n✓ 所有仿真计算完成！")
        
    except Exception as e:
        print(f"\n✗ 仿真过程中出现错误: {e}")
        print("请检查代码和依赖项")
        return

def run_individual_simulations():
    """运行单独的仿真"""
    print_header("单独仿真选项")
    print("请选择要运行的仿真:")
    print("1. 能带图计算")
    print("2. XY面场分布计算")
    print("3. XZ面场分布计算")
    print("4. 运行所有仿真")
    
    choice = input("\n请输入选择 (1-4): ").strip()
    
    if choice == "1":
        print_progress(1, 1, "计算能带图")
        from 3d_photonic_crystal_band_diagram import create_3d_photonic_crystal_band_diagram, analyze_band_gaps
        freqs, k_points = create_3d_photonic_crystal_band_diagram()
        analyze_band_gaps(freqs)
        
    elif choice == "2":
        print_progress(1, 1, "计算XY面场分布")
        from 3d_photonic_crystal_xy_field import create_3d_photonic_crystal_xy_field
        E_field, H_field, freqs = create_3d_photonic_crystal_xy_field()
        
    elif choice == "3":
        print_progress(1, 1, "计算XZ面场分布")
        from 3d_photonic_crystal_xz_field import create_3d_photonic_crystal_xz_field, create_3d_visualization
        E_field, H_field, freqs = create_3d_photonic_crystal_xz_field()
        create_3d_visualization()
        
    elif choice == "4":
        main()
        
    else:
        print("无效选择，请重新运行程序")

if __name__ == "__main__":
    print("三维光子晶体仿真程序")
    print("作者: AI Assistant")
    print("版本: 1.0")
    print("日期: 2024")
    
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        run_individual_simulations()
    else:
        main()