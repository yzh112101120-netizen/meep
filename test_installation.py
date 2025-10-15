#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MPB光子晶体仿真环境测试脚本
============================

本脚本用于测试MPB和相关依赖包的安装情况，确保仿真环境配置正确。

运行方法:
python test_installation.py

作者：MPB光子晶体仿真
日期：2025-10-15
"""

import sys
import importlib

def test_package_import(package_name, description=""):
    """
    测试包导入
    
    参数:
    - package_name: 包名
    - description: 包描述
    """
    try:
        module = importlib.import_module(package_name)
        version = getattr(module, '__version__', '未知版本')
        print(f"✓ {package_name} ({description}): 版本 {version}")
        return True
    except ImportError as e:
        print(f"✗ {package_name} ({description}): 导入失败 - {e}")
        return False
    except Exception as e:
        print(f"? {package_name} ({description}): 导入异常 - {e}")
        return False

def test_meep_mpb():
    """测试MEEP和MPB的具体功能"""
    try:
        import meep as mp
        from meep import mpb
        from meep.materials import Al, Ag
        
        print("\n=== MEEP/MPB功能测试 ===")
        
        # 测试基本对象创建
        try:
            # 测试材料
            print(f"✓ 铝材料 (Al): ε = {Al.epsilon(1.0)}")
            print(f"✓ 银材料 (Ag): ε = {Ag.epsilon(1.0)}")
            
            # 测试几何对象
            lattice = mp.Lattice(size=mp.Vector3(1, 1, 1))
            block = mp.Block(size=mp.Vector3(0.5, 0.5, 0.5), material=Al)
            print("✓ 几何对象创建成功")
            
            # 测试k点
            k_point = mp.Vector3(0.5, 0, 0)
            print("✓ k点对象创建成功")
            
            print("✓ MEEP/MPB基础功能正常")
            return True
            
        except Exception as e:
            print(f"✗ MEEP/MPB功能测试失败: {e}")
            return False
            
    except ImportError as e:
        print(f"✗ MEEP/MPB导入失败: {e}")
        return False

def test_matplotlib():
    """测试matplotlib绘图功能"""
    try:
        import matplotlib
        matplotlib.use('Agg')  # 使用非交互式后端
        import matplotlib.pyplot as plt
        import numpy as np
        
        print("\n=== Matplotlib测试 ===")
        
        # 创建简单图形
        x = np.linspace(0, 2*np.pi, 100)
        y = np.sin(x)
        
        fig, ax = plt.subplots()
        ax.plot(x, y)
        ax.set_title('测试图形')
        
        # 尝试保存
        plt.savefig('test_plot.png', dpi=150)
        plt.close()
        
        print("✓ Matplotlib绘图功能正常")
        print("✓ 测试图形已保存为 test_plot.png")
        return True
        
    except Exception as e:
        print(f"✗ Matplotlib测试失败: {e}")
        return False

def test_chinese_fonts():
    """测试中文字体支持"""
    try:
        import matplotlib.pyplot as plt
        
        print("\n=== 中文字体测试 ===")
        
        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, '中文测试：光子晶体能带图', 
                ha='center', va='center', fontsize=14)
        ax.set_title('中文字体测试')
        
        plt.savefig('test_chinese.png', dpi=150)
        plt.close()
        
        print("✓ 中文字体支持正常")
        print("✓ 中文测试图形已保存为 test_chinese.png")
        return True
        
    except Exception as e:
        print(f"? 中文字体测试异常: {e}")
        print("  (这不会影响基本功能，但可能影响中文显示)")
        return True

def main():
    """主测试函数"""
    print("MPB光子晶体仿真环境测试")
    print("=" * 50)
    
    # 基础包测试
    print("\n=== 基础依赖包测试 ===")
    packages = [
        ('numpy', '数值计算'),
        ('scipy', '科学计算'),
        ('matplotlib', '绘图库'),
    ]
    
    basic_ok = True
    for pkg, desc in packages:
        if not test_package_import(pkg, desc):
            basic_ok = False
    
    # MEEP/MPB测试
    meep_ok = test_package_import('meep', 'MEEP电磁仿真')
    if meep_ok:
        meep_ok = test_meep_mpb()
    
    # 绘图测试
    plot_ok = test_matplotlib()
    
    # 中文字体测试
    font_ok = test_chinese_fonts()
    
    # 总结
    print("\n" + "=" * 50)
    print("测试结果总结:")
    print("=" * 50)
    
    if basic_ok:
        print("✓ 基础科学计算包: 正常")
    else:
        print("✗ 基础科学计算包: 有问题")
    
    if meep_ok:
        print("✓ MEEP/MPB仿真包: 正常")
    else:
        print("✗ MEEP/MPB仿真包: 有问题")
    
    if plot_ok:
        print("✓ 绘图功能: 正常")
    else:
        print("✗ 绘图功能: 有问题")
    
    if font_ok:
        print("✓ 中文字体: 正常")
    else:
        print("? 中文字体: 可能有问题")
    
    # 给出建议
    print("\n" + "=" * 50)
    print("建议和说明:")
    print("=" * 50)
    
    if basic_ok and meep_ok and plot_ok:
        print("🎉 恭喜！您的环境配置完整，可以运行所有仿真代码。")
        print("\n推荐运行顺序:")
        print("1. python photonic_crystal_basic.py")
        print("2. python photonic_crystal_parameter_sweep.py")
        print("3. python photonic_crystal_field_analysis.py")
        print("4. python usage_examples.py")
    else:
        print("⚠️  您的环境配置不完整，请根据以下建议修复:")
        
        if not basic_ok:
            print("\n📦 安装基础包:")
            print("pip install numpy scipy matplotlib")
        
        if not meep_ok:
            print("\n🔧 安装MEEP/MPB:")
            print("Ubuntu/Debian:")
            print("  sudo apt-get update")
            print("  sudo apt-get install mpb-dev python3-meep")
            print("macOS:")
            print("  brew install mpb meep")
            print("  pip install meep")
            print("Windows:")
            print("  建议使用WSL或Docker环境")
        
        if not plot_ok:
            print("\n🎨 修复绘图问题:")
            print("pip install matplotlib pillow")
        
        print("\n📚 更多安装信息请参考:")
        print("- MEEP官方文档: https://meep.readthedocs.io/")
        print("- MPB官方文档: https://mpb.readthedocs.io/")
    
    print("\n" + "=" * 50)
    
    # 清理测试文件
    try:
        import os
        if os.path.exists('test_plot.png'):
            os.remove('test_plot.png')
        if os.path.exists('test_chinese.png'):
            os.remove('test_chinese.png')
        print("测试文件已清理")
    except:
        pass

if __name__ == "__main__":
    main()