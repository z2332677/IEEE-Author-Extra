#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IEEE论文作者信息高级提取工具
"""

import argparse
import json
import re
import requests
from bs4 import BeautifulSoup
import sys
import time
import io

# 设置标准输出编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def extract_all_ieee_authors(url):
    """高级IEEE作者信息提取，尝试获取所有作者"""

    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }

        print(f"正在高级提取IEEE页面作者信息: {url}")
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        page_text = response.text
        soup = BeautifulSoup(response.content, 'html.parser')

        # 初始化结果
        result = {
            "first_author": {},
            "all_authors": [],
            "paper_info": {},
            "source_url": url,
            "extraction_time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "extraction_method": "Advanced_Extraction"
        }

        # 提取论文标题
        title = soup.title.get_text().strip() if soup.title else ""
        title = re.sub(r'\s*\|\s*IEEE.*$', '', title)
        result["paper_info"]["title"] = title

        print("=== 高级作者提取 ===")

        # 方法1: 查找所有作者信息块
        print("方法1: 查找所有作者信息块...")

        # 查找包含"author"且包含"name"的文本块
        author_blocks = []
        lines = page_text.split('\n')

        for i, line in enumerate(lines):
            if '"name"' in line and any('author' in context_line.lower() for context_line in lines[max(0, i-10):i+10]):
                # 提取周围的上下文（前后5行）
                context_start = max(0, i-5)
                context_end = min(len(lines), i+6)
                context = '\n'.join(lines[context_start:context_end])
                author_blocks.append(context)

        print(f"找到 {len(author_blocks)} 个作者信息块")

        # 从每个块中提取作者信息
        for block in author_blocks:
            print(f"处理作者块: {block[:150]}...")

            # 提取姓名
            name_matches = re.findall(r'"name"\s*:\s*"([^"]+)"', block)
            # 提取机构
            affiliation_matches = re.findall(r'"affiliation"\s*:\s*\["([^"]+)"', block)

            for name in name_matches:
                if len(name) > 2 and not name.lower().startswith(('ieee', 'conference', 'proceedings')):
                    affiliation = affiliation_matches[0] if affiliation_matches else ""
                    print(f"  提取到作者: {name} - {affiliation}")

        # 方法2: 使用更智能的JSON提取
        print("\n方法2: 智能JSON提取...")

        # 查找authors字段周围的所有内容
        authors_sections = []
        authors_matches = re.finditer(r'"authors"\s*:\s*\[', page_text)

        for match in authors_matches:
            start_pos = match.start()
            # 从这里开始找完整的数组
            bracket_count = 1
            end_pos = start_pos + len(match.group())

            while end_pos < len(page_text) and bracket_count > 0:
                if page_text[end_pos] == '[':
                    bracket_count += 1
                elif page_text[end_pos] == ']':
                    bracket_count -= 1
                end_pos += 1

            authors_section = page_text[start_pos:end_pos]
            authors_sections.append(authors_section)

        print(f"找到 {len(authors_sections)} 个完整的authors字段")

        for i, section in enumerate(authors_sections):
            print(f"处理authors字段 {i+1}:")
            print(f"  长度: {len(section)} 字符")

            # 尝试解析这个section
            try:
                # 提取所有的作者对象
                author_objects = re.findall(r'\{[^}]*"name"[^}]*\}', section)

                print(f"  找到 {len(author_objects)} 个作者对象")

                for obj in author_objects:
                    print(f"    作者对象: {obj}")

                    name_match = re.search(r'"name"\s*:\s*"([^"]+)"', obj)
                    affiliation_match = re.search(r'"affiliation"\s*:\s*\["([^"]+)"', obj)

                    if name_match:
                        name = name_match.group(1)
                        affiliation = affiliation_match.group(1) if affiliation_match else ""

                        if len(name) > 2:
                            print(f"      解析: {name} - {affiliation}")

            except Exception as e:
                print(f"  解析失败: {e}")

        # 方法3: 直接查找所有name字段并尝试关联affiliation
        print("\n方法3: 关联name和affiliation字段...")

        # 查找所有name和affiliation的位置
        name_positions = []
        for match in re.finditer(r'"name"\s*:\s*"([^"]+)"', page_text):
            name = match.group(1)
            if len(name) > 2 and not name.lower().startswith(('ieee', 'conference', 'proceedings')):
                name_positions.append((match.start(), name))

        affiliation_positions = []
        for match in re.finditer(r'"affiliation"\s*:\s*\["([^"]+)"', page_text):
            affiliation = match.group(1)
            affiliation_positions.append((match.start(), affiliation))

        print(f"找到 {len(name_positions)} 个姓名位置")
        print(f"找到 {len(affiliation_positions)} 个机构位置")

        # 关联姓名和机构
        authors_associated = []
        for name_pos, name in name_positions:
            # 找到最近的机构
            nearest_affiliation = ""
            min_distance = float('inf')

            for aff_pos, affiliation in affiliation_positions:
                distance = abs(aff_pos - name_pos)
                if distance < min_distance and distance < 500:  # 在500个字符内
                    min_distance = distance
                    nearest_affiliation = affiliation

            authors_associated.append({
                "name": name,
                "affiliation": nearest_affiliation,
                "distance": min_distance
            })

        print("关联结果:")
        for author in authors_associated:
            print(f"  {author['name']} - {author['affiliation']} (距离: {author['distance']})")

        # 方法4: 最终的综合提取
        print("\n方法4: 最终综合提取...")

        # 尝试找到最完整的作者信息
        all_authors = []

        # 从方法3的结果中提取
        seen_names = set()
        for author in authors_associated:
            name = author["name"].strip()
            affiliation = author["affiliation"].strip()

            if name and name not in seen_names and len(name) > 3:
                # 过滤明显的非人名
                if not any(word in name.lower() for word in ['university', 'institute', 'laboratory', 'ieee', 'conference']):
                    seen_names.add(name)
                    all_authors.append({
                        "name": name,
                        "affiliation": affiliation
                    })

        print(f"最终提取到 {len(all_authors)} 位作者:")
        for i, author in enumerate(all_authors):
            print(f"  {i+1}. {author['name']} - {author['affiliation']}")

        # 设置结果
        if all_authors:
            result["first_author"] = all_authors[0]
            for i, author in enumerate(all_authors):
                result["all_authors"].append({
                    "order": i + 1,
                    **author
                })

        # 提取DOI
        doi_patterns = [
            r'(?:doi:|DOI:)?\s*(10\.\d+/[^\s&"<>]+)',
            r'doi["\']?\s*:\s*["\']?(10\.\d+/[^\s"\'<>]+)',
        ]

        for pattern in doi_patterns:
            doi_match = re.search(pattern, page_text)
            if doi_match:
                result["paper_info"]["doi"] = doi_match.group(1).strip()
                break

        return result

    except Exception as e:
        print(f"高级提取失败: {e}")
        return {
            "error": str(e),
            "source_url": url,
            "extraction_time": time.strftime("%Y-%m-%d %H:%M:%S")
        }

def main():
    parser = argparse.ArgumentParser(description="IEEE论文作者信息高级提取工具")
    parser.add_argument("--url", required=True, help="IEEE论文页面URL")
    parser.add_argument("--output", "-o", help="输出JSON文件路径 (可选)")
    parser.add_argument("--verbose", "-v", action="store_true", help="显示详细信息")

    args = parser.parse_args()

    result = extract_all_ieee_authors(args.url)

    # 输出结果摘要
    print("\n" + "=" * 60)
    print("高级提取结果摘要:")
    print("=" * 60)

    if "error" in result:
        print(f"❌ 提取失败: {result['error']}")
    else:
        if result.get("first_author", {}).get("name"):
            print(f"✅ 第一作者: {result['first_author']['name']}")
            if result['first_author'].get("affiliation"):
                print(f"📍 所属机构: {result['first_author']['affiliation']}")

        total_authors = len(result.get("all_authors", []))
        print(f"📊 总作者数: {total_authors}")

        if total_authors > 1:
            print("👥 所有作者:")
            for author in result["all_authors"]:
                print(f"   {author['order']}. {author['name']}")

        paper_info = result.get("paper_info", {})
        if paper_info.get("title"):
            print(f"📝 论文标题: {paper_info['title']}")

        if paper_info.get("doi"):
            print(f"🔗 DOI: {paper_info['doi']}")

    print("=" * 60)

    # 输出完整结果
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"详细结果已保存到: {args.output}")
    elif args.verbose:
        print("\n详细JSON结果:")
        print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()