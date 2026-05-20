# TMC5160 SPI 协议分析仪

适用于 Saleae Logic 2 的 TMC5160 步进电机驱动芯片 SPI 协议解析器。

## 功能特性

- 解析 TMC5160 的 SPI 通信协议
- 支持读操作、写操作的识别与显示
- 实时解码寄存器地址和数据值
- 解析状态字节的各标志位（复位、错误、SG2、静止、速度、位置、方向等）
- 三种不同颜色区分写操作、读请求、读结果

## 支持的寄存器

| 地址 | 寄存器名 | 地址 | 寄存器名 |
|------|----------|------|----------|
| 0x00 | GCONF | 0x01 | GSTAT |
| 0x02 | IFCNT | 0x03 | SLAVECONF |
| 0x04 | INP_OUT | 0x05 | X_COMPARE |
| 0x06 | OTP_PROG | 0x07 | OTP_READ |
| 0x08 | FACTORY_CONF | 0x09 | SHORT_CONF |
| 0x0A | DRV_CONF | 0x0B | GLOBAL_SCALER |
| 0x0C | OFFSET_READ | 0x10 | IHOLD_IRUN |
| 0x11 | TPOWERDOWN | 0x12 | TSTEP |
| 0x13 | TPWMTHRS | 0x14 | TCOOLTHRS |
| 0x15 | THIGH | 0x20 | RAMPMODE |
| 0x21 | XACTUAL | 0x22 | VACTUAL |
| 0x23 | VSTART | 0x24 | A1 |
| 0x25 | V1 | 0x26 | AMAX |
| 0x27 | VMAX | 0x28 | DMAX |
| 0x2A | D1 | 0x2B | VSTOP |
| 0x2C | TZEROWAIT | 0x2D | XTARGET |
| 0x33 | VDCMIN | 0x34 | SWMODE |
| 0x35 | RAMPSTAT | 0x36 | XLATCH |
| 0x38 | ENCMODE | 0x39 | XENC |
| 0x3A | ENC_CONST | 0x3B | ENC_STATUS |
| 0x3C | ENC_LATCH | 0x3D | ENC_DEVIATION |
| 0x60-0x69 | MSLUT0-7, SEL, START | 0x6A | MSCNT |
| 0x6B | MSCURACT | 0x6C | CHOPCONF |
| 0x6D | COOLCONF | 0x6E | DCCTRL |
| 0x6F | DRV_STATUS | 0x70 | PWMCONF |
| 0x71 | PWM_SCALE | 0x72 | PWM_AUTO |
| 0x73 | LOST_STEPS | | |

## 状态位说明

| 位 | 标志 | 说明 |
|----|------|------|
| 0 | 复位 | 芯片处于复位状态 |
| 1 | 错误 | 检测到错误 |
| 2 | SG2 | StallGuard2 触发 |
| 3 | 静止 | 电机静止 |
| 4 | 速度 | 电机处于速度模式 |
| 5 | 位置 | 电机处于位置模式 |
| 6 | 左 | 向左运动 |
| 7 | 右 | 向右运动 |

## 安装方法

1. 打开 Saleae Logic 2 软件
2. 点击菜单栏 `File` -> `Load Extension...`
3. 选择本目录下的 `extension.json` 文件
4. 在分析仪面板中选择 `TMC5160`

## 使用说明

1. 将逻辑分析仪连接到 TMC5160 的 SPI 总线（SCK、MOSI、MISO、CS）
2. 添加 SPI 分析仪并正确配置参数
3. 在 SPI 分析仪下方添加 TMC5160 高级分析仪
4. 开始捕获，即可看到解码后的寄存器读写操作

## 输出格式

- **写入** `[寄存器名]: 0x数值 (状态标志)`
- **读请求** `[寄存器名]: 等待返回... (状态标志)`
- **读结果** `[寄存器名]: 0x数值 (状态标志)`

## 技术细节

本分析仪基于 TMC5160 的 SPI 协议规范：
- 每帧 5 字节（1 字节地址 + 4 字节数据）
- 写操作：地址字节最高位为 1
- 读操作：地址字节最高位为 0
- MISO 首字节包含状态信息

## 许可证

MIT License