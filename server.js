const express = require('express');
const path = require('path');
const fs = require('fs');
const glob = require('glob');

const app = express();
const PORT = 3000;

// 配置路径
const MD_DIR = '/Users/dian 1/Documents/度物科技/md_enhanced';
const JSON_DIR = '/Users/dian 1/Documents/度物科技/json';

// 中间件
app.use(express.static('public'));
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// 搜索API
app.get('/api/search', (req, res) => {
    const keywords = req.query.keywords ? req.query.keywords.split(',') : [];
    
    if (keywords.length === 0) {
        return res.json({ results: [] });
    }

    const results = [];
    
    // 读取md文件
    glob('*.md', { cwd: MD_DIR }, (err, mdFiles) => {
        if (err) {
            console.error('Error reading md files:', err);
            return res.status(500).json({ error: '读取文件失败' });
        }

        mdFiles.forEach(mdFile => {
            const mdPath = path.join(MD_DIR, mdFile);
            const jsonPath = path.join(JSON_DIR, mdFile.replace('.md', '.json'));
            
            try {
                // 读取md内容
                const mdContent = fs.readFileSync(mdPath, 'utf-8');
                
                // 检查是否匹配关键词
                const fileNameLower = mdFile.toLowerCase();
                const contentLower = mdContent.toLowerCase();
                
                const matchedKeywords = keywords.filter(kw => {
                    const kwLower = kw.toLowerCase().trim();
                    return fileNameLower.includes(kwLower) || contentLower.includes(kwLower);
                });

                if (matchedKeywords.length > 0) {
                    let aiInterpretation = '';
                    
                    // 尝试读取json文件获取AI解读
                    if (fs.existsSync(jsonPath)) {
                        try {
                            const jsonContent = fs.readFileSync(jsonPath, 'utf-8');
                            const jsonData = JSON.parse(jsonContent);
                            // 尝试获取AI Results Interpretation
                            aiInterpretation = jsonData['AI Results Interpretation'] || 
                                              jsonData['AI Results Interpretation\n'] ||
                                              jsonData.ai_results_interpretation || '';
                        } catch (e) {
                            console.error('Error parsing json:', e);
                        }
                    }

                    results.push({
                        mdFile: mdFile,
                        mdPath: '/api/file/md/' + encodeURIComponent(mdFile),
                        jsonPath: '/api/file/json/' + encodeURIComponent(mdFile.replace('.md', '.json')),
                        matchedKeywords: matchedKeywords,
                        aiInterpretation: aiInterpretation
                    });
                }
            } catch (e) {
                console.error('Error processing file:', mdFile, e);
            }
        });

        res.json({ results: results });
    });
});

// 提供md文件内容
app.get('/api/file/md/:filename', (req, res) => {
    const filename = decodeURIComponent(req.params.filename);
    const filePath = path.join(MD_DIR, filename);
    
    if (fs.existsSync(filePath)) {
        const content = fs.readFileSync(filePath, 'utf-8');
        res.send(content);
    } else {
        res.status(404).send('文件未找到');
    }
});

// 提供json文件内容
app.get('/api/file/json/:filename', (req, res) => {
    const filename = decodeURIComponent(req.params.filename);
    const filePath = path.join(JSON_DIR, filename);
    
    if (fs.existsSync(filePath)) {
        const content = fs.readFileSync(filePath, 'utf-8');
        res.json(JSON.parse(content));
    } else {
        res.status(404).json({ error: '文件未找到' });
    }
});

// 启动服务器
app.listen(PORT, () => {
    console.log(`度物科技文献搜索系统运行在 http://localhost:${PORT}`);
});
