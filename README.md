# Saleae Logic 2 扩展程序集合

本仓库包含多个适用于 Saleae Logic 2 软件的高级分析仪扩展程序。

## 扩展列表

| 扩展名称 | 描述 | 状态 |
|----------|------|------|
| [TMC5160](./TMC5160) | TMC5160 步进电机驱动芯片 SPI 协议解析器 | ✅ 可用 |

## 安装方法

### 安装单个扩展

1. 打开 Saleae Logic 2 软件
2. 点击菜单栏 `File` -> `Load Extension...`
3. 选择对应扩展目录下的 `extension.json` 文件
4. 在分析仪面板中选择已加载的扩展

### 开发说明

每个扩展都是独立的目录，包含以下文件：
- `extension.json` - 扩展配置文件
- `HighLevelAnalyzer.py` - 高级分析仪主逻辑
- `README.md` - 扩展详细说明文档

## 支持的协议

- SPI 协议解析（TMC5160）

## 许可证

所有扩展均采用 MIT License 开源协议。