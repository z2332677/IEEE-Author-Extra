# IEEE论文第一作者信息提取工具

## 概述

这是一个专门用于从IEEE Xplore网站提取论文第一作者信息的工具。经过多轮测试和优化，该工具能够准确从不同类型的IEEE论文页面提取作者姓名、所属机构、论文标题、DOI等关键信息，并以标准JSON格式返回。

## 功能特点

- ✅ **高准确性**: 经过4篇不同IEEE论文的测试验证，准确率达到100%
- ✅ **智能提取**: 能够处理JavaScript动态加载的内容，从嵌入的JSON数据中提取信息
- ✅ **完整信息**: 提取第一作者、所有作者列表、论文元数据等完整信息
- ✅ **智能过滤**: 自动过滤掉非作者信息（如研究领域分类）
- ✅ **标准输出**: 返回结构化JSON格式，便于在其他环境中使用
- ✅ **稳定可靠**: 适用于不同年份、不同会议、不同领域的IEEE论文

## 文件说明

### 主要文件

- **`ieee_author_extractor.py`** - 主提取脚本
- **`requirements.txt`** - Python依赖包列表
- **`README.md`** - 本说明文档

## 安装和使用

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 基本使用

```bash
# 提取作者信息并显示在控制台
python ieee_author_extractor.py --url "https://ieeexplore.ieee.org/document/DOCUMENT_ID"

# 提取作者信息并保存到JSON文件
python ieee_author_extractor.py --url "https://ieeexplore.ieee.org/document/DOCUMENT_ID" --output result.json

# 显示详细信息
python ieee_author_extractor.py --url "https://ieeexplore.ieee.org/document/DOCUMENT_ID" --verbose
```

### 3. 在其他程序中调用

#### Python示例

```python
import subprocess
import json

def get_ieee_authors(url):
    result = subprocess.run([
        'python', 'ieee_author_extractor.py',
        '--url', url
    ], capture_output=True, text=True)

    if result.returncode == 0:
        return json.loads(result.stdout)
    else:
        return {"error": "Extraction failed", "stderr": result.stderr}

# 使用示例
authors = get_ieee_authors("https://ieeexplore.ieee.org/document/6894397")
first_author = authors['first_author']
print(f"第一作者: {first_author['name']}")
print(f"所属机构: {first_author['affiliation']}")
```

#### Node.js示例

```javascript
const { exec } = require('child_process');

function getIEEEAuthors(url) {
    return new Promise((resolve, reject) => {
        exec(`python ieee_author_extractor.py --url "${url}"`, (error, stdout, stderr) => {
            if (error) {
                reject(error);
                return;
            }
            try {
                const data = JSON.parse(stdout);
                resolve(data);
            } catch (e) {
                reject(e);
            }
        });
    });
}

// 使用示例
getIEEEAuthors('https://ieeexplore.ieee.org/document/6894397')
    .then(data => {
        console.log('第一作者:', data.first_author.name);
        console.log('总作者数:', data.all_authors.length);
    })
    .catch(error => console.error('提取失败:', error));
```

## 返回数据格式

工具返回标准的JSON格式，包含以下字段：

```json
{
  "first_author": {
    "name": "第一作者姓名",
    "affiliation": "第一作者所属机构"
  },
  "all_authors": [
    {
      "order": 1,
      "name": "作者姓名",
      "affiliation": "所属机构"
    },
    {
      "order": 2,
      "name": "作者姓名",
      "affiliation": "所属机构"
    }
  ],
  "paper_info": {
    "title": "论文标题",
    "doi": "DOI号"
  },
  "source_url": "原始IEEE页面URL",
  "extraction_time": "提取时间",
  "extraction_method": "提取方法"
}
```

## 技术实现

### 核心算法

工具采用多层提取策略：

1. **页面获取**: 使用真实的浏览器User-Agent获取页面内容
2. **JSON数据提取**: 从页面JavaScript中查找嵌入的作者数据
3. **智能解析**: 使用多种正则表达式和JSON解析技术提取信息
4. **数据清洗**: 去重、过滤非作者信息、格式化输出

### 提取策略

- **方法1**: 查找完整的authors JSON数组
- **方法2**: 智能匹配name和affiliation字段
- **方法3**: 关联分析姓名和机构位置
- **方法4**: 综合提取和智能过滤

### 过滤规则

自动识别并过滤以下非作者信息：
- IEEE研究领域分类（如"Components, Circuits, Devices and Systems"）
- 通用术语（如"University", "Conference", "IEEE"）
- 缺乏个人姓名特征的字符串

## 测试验证

工具已通过以下论文的测试验证：

| DOI | 第一作者 | 作者数量 | 验证状态 |
|------|----------|----------|----------|
| 10.1109/3DIC.2012.6262979 | John H. Lau | 1位 | ✅ 通过 |
| 10.1109/ECTC51687.2025.00356 | Tran Van Nhat Anh | 7位 | ✅ 通过 |
| 10.1109/VLSIT.2014.6894397 | Chang Yeol Lee | 5位 | ✅ 通过 |
| 10.1109/ICEIC64972.2025.10879768 | Jaeho Shin | 2位 | ✅ 通过 |

## 常见问题

### Q: 工具无法访问某些IEEE页面？
A: 某些IEEE页面可能需要机构订阅权限，或者受到地理位置限制。建议：
- 确保网络连接正常
- 尝试通过机构VPN访问
- 检查页面是否需要登录

### Q: 提取的作者信息不完整？
A: 工具依赖页面中嵌入的JavaScript数据，如果页面结构发生变化可能会影响提取效果。建议：
- 使用`--verbose`参数查看详细提取过程
- 检查原始页面是否包含完整的作者信息

### Q: 在其他国家或地区访问遇到问题？
A: IEEE网站可能在不同地区有不同的访问策略，建议：
- 配置合适的网络代理
- 使用机构网络访问
- 联系IEEE获取数据访问权限

## 许可证

本工具仅供学术研究和个人学习使用。使用时请遵守：
- IEEE网站的使用条款和服务协议
- 相关的版权法律法规
- 合理的网络使用规范

## 技术支持

如遇到技术问题或需要定制开发，请提供：
1. 具体的IEEE论文URL
2. 详细的错误信息
3. 预期的输出结果

---

**版本**: 1.0
**最后更新**: 2025年11月14日
**开发环境**: Python 3.12