document.addEventListener('DOMContentLoaded', function() {
    const optionCheckboxes = document.querySelectorAll('input[name="keyword"]');
    const customSection = document.getElementById('customSection');
    const customInput = document.getElementById('customKeyword');
    const searchBtn = document.getElementById('searchBtn');

    // 监听"其他"选项
    optionCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function() {
            if (this.value === '其他' && this.checked) {
                customSection.style.display = 'block';
                customInput.focus();
            } else if (this.value === '其他' && !this.checked) {
                customSection.style.display = 'none';
                customInput.value = '';
            }
        });
    });

    // 搜索按钮点击
    searchBtn.addEventListener('click', function() {
        const selectedKeywords = [];
        
        // 获取选中的预设选项
        optionCheckboxes.forEach(checkbox => {
            if (checkbox.checked && checkbox.value !== '其他') {
                selectedKeywords.push(checkbox.value);
            }
        });

        // 获取自定义输入
        const customValue = customInput.value.trim();
        if (customValue) {
            selectedKeywords.push(customValue);
        }

        if (selectedKeywords.length === 0) {
            alert('请至少选择一个关键词');
            return;
        }

        // 获取AND/OR选项
        const logicValue = document.querySelector('input[name="logic"]:checked').value;

        // 跳转到结果页面
        const keywordStr = encodeURIComponent(selectedKeywords.join(','));
        window.location.href = `result.html?keywords=${keywordStr}&logic=${logicValue}`;
    });

    // 回车键支持
    customInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            searchBtn.click();
        }
    });
});
