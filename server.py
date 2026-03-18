#!/usr/bin/env python3
"""
度物科技文献搜索系统 - Python版后端
需要安装: pip install flask
"""

from flask import Flask, request, jsonify, send_from_directory, abort
import os
import glob as glob_lib
import json
from urllib.parse import unquote

app = Flask(__name__, static_folder='public')

# 配置路径
MD_DIR = '/Users/dian 1/Documents/度物科技/md_enhanced'
JSON_DIR = '/Users/dian 1/Documents/度物科技/json'

@app.route('/')
def index():
    return send_from_directory('public', 'index.html')

@app.route('/result.html')
def result():
    return send_from_directory('public', 'result.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('public', filename)

@app.route('/api/search')
def search():
    keywords_param = request.args.get('keywords', '')
    keywords = [k.strip() for k in keywords_param.split(',') if k.strip()]
    logic = request.args.get('logic', 'OR').upper()
    
    if not keywords:
        return jsonify({'results': []})
    
    results = []
    
    # 检查目录是否存在
    if not os.path.isdir(MD_DIR):
        return jsonify({'error': f'MD目录不存在: {MD_DIR}'}), 500
    
    # 获取md文件列表
    md_pattern = os.path.join(MD_DIR, '*.md')
    md_files = glob_lib.glob(md_pattern)
    
    for md_path in md_files:
        md_file = os.path.basename(md_path)
        
        # 尝试匹配JSON文件
        json_filename = None
        json_path = None
        
        # 从md文件名提取PIIS编号
        import re
        md_match = re.search(r'(PIIS[0-9]+)', md_file, re.IGNORECASE)
        md_piis = md_match.group(1) if md_match else None
        
        # 尝试多种JSON命名模式
        for json_name in os.listdir(JSON_DIR):
            if md_piis:
                # 精确匹配PIIS编号
                if md_piis.upper() in json_name.upper():
                    json_filename = json_name
                    json_path = os.path.join(JSON_DIR, json_name)
                    break
            else:
                # 非PIIS编号的文件，用作者名+期刊匹配
                # 提取md文件中的英文关键词
                md_keywords = set(re.findall(r'[a-zA-Z]+', md_file.lower()))
                md_keywords = {k for k in md_keywords if len(k) > 2 and k not in ['enhanced', 'md', 'and', 'et', 'al', 'cell', 'nature', 'science']}
                
                # 提取json文件中的关键词
                json_keywords = set(re.findall(r'[a-zA-Z]+', json_name.lower()))
                json_keywords = {k for k in json_keywords if len(k) > 2 and k not in ['literature', 'summary', 'with', 'info', 'json', 'cell', 'nature', 'science']}
                
                # 匹配：md的关键词和json的关键词有交集
                if md_keywords & json_keywords:
                    json_filename = json_name
                    json_path = os.path.join(JSON_DIR, json_name)
                    break
        
        try:
            # 读取md内容
            with open(md_path, 'r', encoding='utf-8') as f:
                md_content = f.read()
            
            # 检查关键词匹配
            file_name_lower = md_file.lower()
            content_lower = md_content.lower()
            
            matched_keywords = [
                kw for kw in keywords 
                if kw.lower() in file_name_lower or kw.lower() in content_lower
            ]
            
            # AND逻辑：需要匹配所有关键词；OR逻辑：匹配任一关键词
            if logic == 'AND':
                should_include = len(matched_keywords) == len(keywords)
            else:
                should_include = len(matched_keywords) > 0
            
            if should_include:
                # 从md文件中提取Correspondence行的https链接
                paper_link = ''
                lines = md_content.split('\n')
                for i, line in enumerate(lines):
                    if 'correspondence' in line.lower():
                        # 查找后续行中的https链接（扩大搜索范围到150行）
                        for j in range(i, min(i+150, len(lines))):
                            if 'https://' in lines[j] and 'doi.org' in lines[j]:
                                import re
                                links = re.findall(r'<?(https://[^\s<>\]>"]+)>?', lines[j])
                                if links:
                                    paper_link = links[-1]
                                break
                        break
                
                # 提取md文件的第一个# 或## 标题作为文献标题（排除特定关键词）
                paper_title = ''
                skip_keywords = ['graphical abstract', 'authors', 'correspondence', 'in brief', 'highlights', 
                                'graphique', 'auteur', 'correspondance', 'en bref', 'points forts',
                                '摘要', '作者', '通讯', '简介', '亮点']
                for line in md_content.split('\n'):
                    line_stripped = line.strip()
                    if line_stripped.startswith('# '):
                        title = line_stripped[2:].strip()
                        # 排除图片链接
                        if title and not title.startswith('!'):
                            paper_title = title
                            break
                    elif line_stripped.startswith('## '):
                        title = line_stripped[3:].strip()
                        # 排除特定关键词
                        if title:
                            title_lower = title.lower()
                            if not any(kw in title_lower for kw in skip_keywords):
                                if not title.startswith('!'):
                                    paper_title = title
                                    break
                
                # 获取JSON的title和summary
                json_titles_summaries = []
                if json_path and os.path.exists(json_path):
                    try:
                        with open(json_path, 'r', encoding='utf-8') as f:
                            json_data = json.load(f)
                        
                        # JSON可能是列表或字典
                        if isinstance(json_data, list):
                            for item in json_data:  # 显示全部
                                if isinstance(item, dict):
                                    title = item.get('title', '')
                                    summary = item.get('summary', '')
                                    if title:
                                        json_titles_summaries.append({'title': title, 'summary': summary})
                        elif isinstance(json_data, dict):
                            # 尝试获取AI Results Interpretation
                            ai_interpretation = json_data.get('AI Results Interpretation', '')
                            if not ai_interpretation:
                                ai_interpretation = json_data.get('AI Results Interpretation\n', '')
                    except Exception as e:
                        print(f'读取JSON出错 {json_filename}: {e}')
                
                results.append({
                    'mdFile': md_file,
                    'paperTitle': paper_title,
                    'mdPath': f'/api/file/md/{md_file}',
                    'jsonPath': f'/api/file/json/{json_filename}' if json_filename else '',
                    'matchedKeywords': matched_keywords,
                    'jsonTitlesSummaries': json_titles_summaries,
                    'paperLink': paper_link
                })
                
        except Exception as e:
            print(f'处理文件出错 {md_file}: {e}')
            continue
    
    return jsonify({'results': results})

@app.route('/api/file/md/<filename>')
def serve_md(filename):
    filename = unquote(filename)
    return send_from_directory(MD_DIR, filename)

@app.route('/api/file/json/<filename>')
def serve_json(filename):
    filename = unquote(filename)
    return send_from_directory(JSON_DIR, filename)

if __name__ == '__main__':
    print(f"度物科技文献搜索系统运行在 http://localhost:3000")
    print(f"MD目录: {MD_DIR}")
    print(f"JSON目录: {JSON_DIR}")
    app.run(host='0.0.0.0', port=3000, debug=True)
