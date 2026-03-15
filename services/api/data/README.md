# 数据导入模板

此目录包含预置词书数据，用于导入到数据库中。

## CSV文件格式

```csv
word,phonetic_us,phonetic_uk,pos,definition,definition_cn,example,example_cn
ability,əˈbɪləti,əˈbɪləti,n.,the power or skill to do something,能力；才能,She has the ability to solve this problem.,她有能力解决这个问题。
```

### 字段说明

| 字段 | 必填 | 说明 |
|------|------|------|
| word | 是 | 单词 |
| phonetic_us | 否 | 美式音标 |
| phonetic_uk | 否 | 英式音标 |
| pos | 否 | 词性 (n./v./adj./adv.等) |
| definition | 是 | 英文释义 |
| definition_cn | 否 | 中文释义 |
| example | 否 | 例句 |
| example_cn | 否 | 例句中文翻译 |

## 使用方法

```bash
# 进入API服务目录
cd services/api

# 导入单个词书
python -m scripts.import_words --book data/cet4.csv --name "四级词汇"

# 导入所有预置词书
python -m scripts.import_words --all

# 创建常用标签
python -m scripts.import_words --tags
```

## 预置词书

- `cet4.csv` - 四级词汇示例（20词）
- `cet6.csv` - 六级词汇示例（20词）

注意：当前为示例数据，完整词库需要单独准备。