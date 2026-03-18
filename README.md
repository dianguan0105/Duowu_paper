# 度物科技文献搜索系统

## 项目结构

```
duowu-search/
├── package.json          # Node.js依赖配置（可选）
├── server.js             # Node.js后端服务器
├── server.py             # Python后端服务器（推荐）
├── requirements.txt     # Python依赖
├── public/
│   ├── index.html        # 搜索页面（首页）
│   ├── result.html       # 搜索结果页面
│   ├── style.css        # 样式文件
│   └── script.js        # 前端JavaScript
└── README.md
```

## 后端文件清单

### 必需文件

| 文件 | 说明 |
|------|------|
| `server.py` | Python后端服务器（推荐） |
| `requirements.txt` | Python依赖（flask） |
| `public/index.html` | 搜索页面 |
| `public/result.html` | 结果页面 |
| `public/style.css` | 样式（渐变橙色按钮） |
| `public/script.js` | 前端逻辑 |

### 可选文件

| 文件 | 说明 |
|------|------|
| `server.js` | Node.js版本后端（需要Node.js） |
| `package.json` | Node.js依赖配置 |

## 安装和运行

### 方式一：Python（推荐）

```bash
# 1. 进入项目目录
cd duowu-search

# 2. 安装依赖
pip install flask

# 3. 启动服务器
python server.py
```

### 方式二：Node.js

```bash
# 1. 进入项目目录
cd duowu-search

# 2. 安装依赖
npm install

# 3. 启动服务器
npm start
```

服务器启动后访问：**http://localhost:3000**

## 数据文件路径配置

在 `server.py` 中修改：

```python
MD_DIR = '/Users/dian 1/Documents/度物科技/md_enhanced'
JSON_DIR = '/Users/dian 1/Documents/度物科技/json'
```

## 功能说明

1. **搜索页面** - 选择多个关键词（可多选）：
   - 微生物、水稻、玉米、苜蓿、小麦、蛋白质、单细胞
   - 其他（自定义输入）

2. **结果页面** - 显示匹配的文献：
   - MD文件下载/查看链接
   - JSON文件下载/查看链接
   - **AI Results Interpretation** 内容（核心！）
   - 匹配的关键词标签

3. **按钮样式** - 渐变橙色：
   ```css
   background: linear-gradient(135deg, #ff6b35 0%, #f7931e 100%);
   ```

## GitHub 部署

### 静态页面部署（推荐用于展示）

1. 创建GitHub仓库，上传所有文件
2. 在Vercel、Netlify或Railway上部署
3. 修改`server.py`中的路径为相对路径或云存储路径

### 注意事项

- 当前配置读取你本地的 `/Users/dian 1/Documents/度物科技/` 目录
- 部署到云端需要修改为云存储路径（如AWS S3、阿里云OSS等）
