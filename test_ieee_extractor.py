#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IEEE论文作者信息提取工具 - 测试脚本

这个脚本用于验证IEEE作者提取工具的功能和准确性
"""

import subprocess
import json
import unittest
from typing import Dict, Any, List

# 测试用的IEEE论文URL
TEST_URLS = [
    {
        "url": "https://ieeexplore.ieee.org/document/6262979",
        "expected_first_author": "John H. Lau",
        "expected_authors_count": 1,
        "description": "单作者论文测试"
    },
    {
        "url": "https://ieeexplore.ieee.org/document/6894397",
        "expected_first_author": "Chang Yeol Lee",
        "expected_authors_count": 5,
        "description": "多作者论文测试"
    },
    {
        "url": "https://ieeexplore.ieee.org/document/10879768",
        "expected_first_author": "Jaeho Shin",
        "expected_authors_count": 2,
        "description": "新论文测试"
    }
]

def run_extractor(url: str) -> Dict[str, Any]:
    """运行IEEE作者提取工具"""
    cmd = ['python', 'ieee_author_extractor.py', '--url', url]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode == 0:
            return json.loads(result.stdout)
        else:
            return {"error": result.stderr, "returncode": result.returncode}

    except subprocess.TimeoutExpired:
        return {"error": "Timeout"}
    except Exception as e:
        return {"error": str(e)}


def test_single_extraction():
    """测试单篇论文提取"""
    print("=" * 60)
    print("IEEE论文作者信息提取工具 - 单篇论文测试")
    print("=" * 60)

    for i, test_case in enumerate(TEST_URLS):
        print(f"\n测试 {i+1}: {test_case['description']}")
        print(f"URL: {test_case['url']}")
        print("-" * 40)

        result = run_extractor(test_case['url'])

        if 'error' in result:
            print(f"❌ 测试失败: {result['error']}")
            continue

        # 验证第一作者
        first_author = result.get('first_author', {})
        actual_first_author = first_author.get('name', '')

        if actual_first_author == test_case['expected_first_author']:
            print(f"✅ 第一作者正确: {actual_first_author}")
        else:
            print(f"❌ 第一作者错误:")
            print(f"   期望: {test_case['expected_first_author']}")
            print(f"   实际: {actual_first_author}")

        # 验证作者数量
        actual_authors_count = len(result.get('all_authors', []))

        if actual_authors_count >= test_case['expected_authors_count']:
            print(f"✅ 作者数量正确: {actual_authors_count}")
        else:
            print(f"⚠️  作者数量可能不完整:")
            print(f"   期望: ≥{test_case['expected_authors_count']}")
            print(f"   实际: {actual_authors_count}")

        # 显示作者列表
        all_authors = result.get('all_authors', [])
        print(f"👥 作者列表:")
        for j, author in enumerate(all_authors[:5]):  # 只显示前5位
            print(f"   {j+1}. {author.get('name', 'N/A')}")

        if len(all_authors) > 5:
            print(f"   ... 还有 {len(all_authors) - 5} 位作者")

        # 显示论文信息
        paper_info = result.get('paper_info', {})
        print(f"📝 论文标题: {paper_info.get('title', 'N/A')}")
        print(f"🔗 DOI: {paper_info.get('doi', 'N/A')}")

    print("\n" + "=" * 60)
    print("单篇论文测试完成!")
    print("=" * 60)


def test_batch_extraction():
    """测试批量提取"""
    print("\n\n" + "=" * 60)
    print("IEEE论文作者信息提取工具 - 批量提取测试")
    print("=" * 60)

    urls = [case['url'] for case in TEST_URLS]
    print(f"将批量提取 {len(urls)} 篇论文的作者信息...")

    results = []
    successful = 0
    failed = 0

    for i, url in enumerate(urls):
        print(f"\n处理第 {i+1}/{len(urls)} 篇论文...")
        result = run_extractor(url)

        if 'error' in result:
            print(f"❌ 提取失败: {result['error']}")
            failed += 1
        else:
            print(f"✅ 提取成功: {len(result.get('all_authors', []))} 位作者")
            successful += 1

        results.append(result)

    print(f"\n📊 批量提取结果:")
    print(f"   总论文数: {len(urls)}")
    print(f"   成功提取: {successful}")
    print(f"   提取失败: {failed}")
    print(f"   成功率: {successful/len(urls)*100:.1f}%")

    # 保存批量结果
    output_file = "test_batch_results.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            'summary': {
                'total': len(urls),
                'successful': successful,
                'failed': failed,
                'success_rate': f"{successful/len(urls)*100:.1f}%"
            },
            'results': results
        }, f, ensure_ascii=False, indent=2)

    print(f"💾 测试结果已保存到: {output_file}")


def test_json_output():
    """测试JSON输出功能"""
    print("\n\n" + "=" * 60)
    print("IEEE论文作者信息提取工具 - JSON输出测试")
    print("=" * 60)

    test_url = TEST_URLS[1]['url']  # 使用多作者论文
    output_file = "test_output.json"

    print(f"测试URL: {test_url}")
    print(f"输出文件: {output_file}")

    # 运行提取工具并输出到文件
    cmd = ['python', 'ieee_author_extractor.py', '--url', test_url, '--output', output_file]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

        if result.returncode == 0:
            print("✅ JSON输出成功")

            # 验证输出文件
            try:
                with open(output_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                print(f"✅ JSON文件格式正确")
                print(f"📊 文件大小: {len(json.dumps(data, ensure_ascii=False))} 字符")
                print(f"👤 包含作者数: {len(data.get('all_authors', []))}")

            except Exception as e:
                print(f"❌ JSON文件验证失败: {e}")

        else:
            print(f"❌ JSON输出失败: {result.stderr}")

    except Exception as e:
        print(f"❌ 测试执行失败: {e}")


def main():
    """运行所有测试"""
    print("开始IEEE论文作者信息提取工具测试...")

    try:
        # 运行各项测试
        test_single_extraction()
        test_batch_extraction()
        test_json_output()

        print("\n\n" + "🎉 所有测试完成!")

    except KeyboardInterrupt:
        print("\n\n⚠️  测试被用户中断")
    except Exception as e:
        print(f"\n\n❌ 测试过程中发生错误: {e}")


if __name__ == "__main__":
    main()