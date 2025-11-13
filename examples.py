#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IEEE论文作者信息提取工具 - 使用示例

这个文件展示了如何在不同的编程环境中使用IEEE作者提取工具
"""

import subprocess
import json
import time
from typing import Dict, Any, List, Optional

def extract_ieee_authors(url: str, output_file: Optional[str] = None, verbose: bool = False) -> Dict[str, Any]:
    """
    提取IEEE论文作者信息

    Args:
        url (str): IEEE论文页面URL
        output_file (str, optional): 输出JSON文件路径
        verbose (bool): 是否显示详细信息

    Returns:
        Dict[str, Any]: 包含作者信息的字典
    """
    cmd = ['python', 'ieee_author_extractor.py', '--url', url]

    if output_file:
        cmd.extend(['--output', output_file])

    if verbose:
        cmd.append('--verbose')

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode == 0:
            return json.loads(result.stdout)
        else:
            return {
                "error": "Extraction failed",
                "stderr": result.stderr,
                "returncode": result.returncode
            }

    except subprocess.TimeoutExpired:
        return {"error": "Timeout after 60 seconds"}
    except Exception as e:
        return {"error": f"Exception occurred: {str(e)}"}


def batch_extract_ieee_authors(urls: List[str], delay: float = 2.0) -> List[Dict[str, Any]]:
    """
    批量提取多篇IEEE论文的作者信息

    Args:
        urls (List[str]): IEEE论文URL列表
        delay (float): 请求间隔时间（秒）

    Returns:
        List[Dict[str, Any]]: 提取结果列表
    """
    results = []

    for i, url in enumerate(urls):
        print(f"处理第 {i+1}/{len(urls)} 篇论文: {url}")

        result = extract_ieee_authors(url, verbose=False)

        # 添加元数据
        result['batch_index'] = i + 1
        result['total_papers'] = len(urls)
        result['extraction_timestamp'] = time.strftime("%Y-%m-%d %H:%M:%S")

        results.append(result)

        # 添加延迟避免过频请求
        if i < len(urls) - 1:
            time.sleep(delay)

    return results


def analyze_authors_results(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    分析提取结果

    Args:
        results (List[Dict[str, Any]]): 提取结果列表

    Returns:
        Dict[str, Any]: 分析结果
    """
    successful_extractions = [r for r in results if 'error' not in r]
    failed_extractions = [r for r in results if 'error' in r]

    total_authors = sum(len(r.get('all_authors', [])) for r in successful_extractions)
    unique_institutions = set()

    for result in successful_extractions:
        for author in result.get('all_authors', []):
            if author.get('affiliation'):
                unique_institutions.add(author['affiliation'])

    analysis = {
        'total_papers': len(results),
        'successful_extractions': len(successful_extractions),
        'failed_extractions': len(failed_extractions),
        'success_rate': f"{len(successful_extractions)/len(results)*100:.1f}%",
        'total_authors': total_authors,
        'unique_institutions': len(unique_institutions),
        'average_authors_per_paper': f"{total_authors/len(successful_extractions):.1f}" if successful_extractions else 0
    }

    return analysis


def main():
    """主函数 - 演示各种使用场景"""

    print("=" * 60)
    print("IEEE论文作者信息提取工具 - 使用示例")
    print("=" * 60)

    # 示例1: 单篇论文提取
    print("\n1. 单篇论文提取示例:")
    print("-" * 30)

    test_url = "https://ieeexplore.ieee.org/document/6894397"
    print(f"URL: {test_url}")

    result = extract_ieee_authors(test_url, verbose=True)

    if 'error' in result:
        print(f"❌ 提取失败: {result['error']}")
    else:
        first_author = result.get('first_author', {})
        all_authors = result.get('all_authors', [])
        paper_info = result.get('paper_info', {})

        print(f"✅ 提取成功!")
        print(f"📝 论文标题: {paper_info.get('title', 'N/A')}")
        print(f"👤 第一作者: {first_author.get('name', 'N/A')}")
        if first_author.get('affiliation'):
            print(f"🏢 所属机构: {first_author['affiliation']}")
        print(f"👥 总作者数: {len(all_authors)}")
        print(f"🔗 DOI: {paper_info.get('doi', 'N/A')}")

    # 示例2: 批量提取
    print("\n\n2. 批量提取示例:")
    print("-" * 30)

    test_urls = [
        "https://ieeexplore.ieee.org/document/6262979",
        "https://ieeexplore.ieee.org/document/6894397",
        "https://ieeexplore.ieee.org/document/10879768"
    ]

    print(f"将处理 {len(test_urls)} 篇论文...")

    batch_results = batch_extract_ieee_authors(test_urls, delay=1.0)

    # 分析结果
    analysis = analyze_authors_results(batch_results)

    print(f"\n📊 批量提取结果分析:")
    print(f"   总论文数: {analysis['total_papers']}")
    print(f"   成功提取: {analysis['successful_extractions']}")
    print(f"   提取失败: {analysis['failed_extractions']}")
    print(f"   成功率: {analysis['success_rate']}")
    print(f"   总作者数: {analysis['total_authors']}")
    print(f"   独立机构数: {analysis['unique_institutions']}")
    print(f"   平均作者数: {analysis['average_authors_per_paper']}")

    # 保存批量结果
    output_file = "batch_extraction_results.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            'analysis': analysis,
            'results': batch_results
        }, f, ensure_ascii=False, indent=2)

    print(f"\n💾 批量结果已保存到: {output_file}")

    # 示例3: 详细结果展示
    print("\n\n3. 详细结果展示:")
    print("-" * 30)

    for i, result in enumerate(batch_results):
        print(f"\n📄 论文 {i+1}:")
        if 'error' in result:
            print(f"   ❌ 提取失败: {result['error']}")
        else:
            paper_info = result.get('paper_info', {})
            print(f"   📝 标题: {paper_info.get('title', 'N/A')[:60]}...")
            print(f"   👤 作者: {len(result.get('all_authors', []))} 位")
            print(f"   🔗 DOI: {paper_info.get('doi', 'N/A')}")

    print("\n" + "=" * 60)
    print("示例演示完成!")
    print("=" * 60)


if __name__ == "__main__":
    main()