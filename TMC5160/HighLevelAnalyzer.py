from saleae.analyzers import HighLevelAnalyzer, AnalyzerFrame

class Hla(HighLevelAnalyzer):
    # --- TMC5160 寄存器地址映射 ---
    REG_MAP = {
        0x00: "GCONF", 0x01: "GSTAT", 0x02: "IFCNT", 0x03: "SLAVECONF",
        0x04: "INP_OUT", 0x05: "X_COMPARE", 0x06: "OTP_PROG", 0x07: "OTP_READ",
        0x08: "FACTORY_CONF", 0x09: "SHORT_CONF", 0x0A: "DRV_CONF", 0x0B: "GLOBAL_SCALER",
        0x0C: "OFFSET_READ", 0x10: "IHOLD_IRUN", 0x11: "TPOWERDOWN", 0x12: "TSTEP",
        0x13: "TPWMTHRS", 0x14: "TCOOLTHRS", 0x15: "THIGH", 0x20: "RAMPMODE",
        0x21: "XACTUAL", 0x22: "VACTUAL", 0x23: "VSTART", 0x24: "A1",
        0x25: "V1", 0x26: "AMAX", 0x27: "VMAX", 0x28: "DMAX",
        0x2A: "D1", 0x2B: "VSTOP", 0x2C: "TZEROWAIT", 0x2D: "XTARGET",
        0x33: "VDCMIN", 0x34: "SWMODE", 0x35: "RAMPSTAT", 0x36: "XLATCH",
        0x38: "ENCMODE", 0x39: "XENC", 0x3A: "ENC_CONST", 0x3B: "ENC_STATUS",
        0x3C: "ENC_LATCH", 0x3D: "ENC_DEVIATION", 0x60: "MSLUT0", 0x61: "MSLUT1",
        0x62: "MSLUT2", 0x63: "MSLUT3", 0x64: "MSLUT4", 0x65: "MSLUT5",
        0x66: "MSLUT6", 0x67: "MSLUT7", 0x68: "MSLUTSEL", 0x69: "MSLUTSTART",
        0x6A: "MSCNT", 0x6B: "MSCURACT", 0x6C: "CHOPCONF", 0x6D: "COOLCONF",
        0x6E: "DCCTRL", 0x6F: "DRV_STATUS", 0x70: "PWMCONF", 0x71: "PWM_SCALE",
        0x72: "PWM_AUTO", 0x73: "LOST_STEPS"
    }

    # 定义三种不同的类型，Logic 2 会分配三种不同的颜色
    # 技巧：如果想变色，可以修改这里的 key 名（如将 'write' 改为 'tmc_write_op'）
    result_types = {
        'write_type': { 'format': '写入 [{{data.reg}}]: {{data.val}} ({{data.flags}})' },
        'read_req_type': { 'format': '读请求 [{{data.reg}}]: {{data.val}} ({{data.flags}})' },
        'read_res_type': { 'format': '读结果 [{{data.reg}}]: {{data.val}} ({{data.flags}})' }
    }

    def __init__(self):
        self._byte_count = 0
        self._mosi_bytes = []
        self._miso_bytes = []
        self._start_time = None
        self._pending_read_reg = None 

    def decode(self, frame: AnalyzerFrame):
        if frame.type != 'result': return

        if self._byte_count == 0: self._start_time = frame.start_time
        self._mosi_bytes.append(frame.data['mosi'][0])
        self._miso_bytes.append(frame.data['miso'][0])
        self._byte_count += 1

        if self._byte_count == 5:
            # 1. 基础解析
            addr_byte = self._mosi_bytes[0]
            is_write_op = (addr_byte & 0x80) != 0
            reg_addr = addr_byte & 0x7F
            reg_name = self.REG_MAP.get(reg_addr, f"0x{reg_addr:02X}")

            miso_val = (self._miso_bytes[1] << 24) | (self._miso_bytes[2] << 16) | \
                       (self._miso_bytes[3] << 8) | self._miso_bytes[4]
            mosi_val = (self._mosi_bytes[1] << 24) | (self._mosi_bytes[2] << 16) | \
                       (self._mosi_bytes[3] << 8) | self._mosi_bytes[4]

            # 2. 状态机逻辑与颜色分配
            target_frame_type = 'write_type'
            display_type = ""
            display_reg = reg_name
            display_val = ""

            # 检查是否为读结果返回帧
            if self._pending_read_reg is not None:
                target_frame_type = 'read_res_type' # 结果帧对应一种颜色
                display_type = "READ_RES"
                display_reg = self._pending_read_reg
                display_val = f"0x{miso_val:08X}"
                self._pending_read_reg = None 
            
            # 判断是新写操作还是读请求
            elif is_write_op:
                target_frame_type = 'write_type' # 写操作对应另一种颜色
                display_type = "WRITE"
                display_val = f"0x{mosi_val:08X}"
            else:
                target_frame_type = 'read_req_type' # 读请求对应第三种颜色
                display_type = "READ_REQ"
                display_val = "等待返回..."
                self._pending_read_reg = reg_name 

            # 3. 状态位解析
            status_byte = self._miso_bytes[0]
            status_list = []
            if status_byte & 0x01: status_list.append("复位")
            if status_byte & 0x02: status_list.append("错误")
            if status_byte & 0x04: status_list.append("SG2")
            if status_byte & 0x08: status_list.append("静止")
            if status_byte & 0x10: status_list.append("速度")
            if status_byte & 0x20: status_list.append("位置")
            if status_byte & 0x40: status_list.append("左")
            if status_byte & 0x80: status_list.append("右")
            flags_str = "|".join(status_list) if status_list else "OK"

            # 4. 构建并返回对应的类型帧
            res = AnalyzerFrame(target_frame_type, self._start_time, frame.end_time, {
                'type': display_type,
                'reg': display_reg,
                'val': display_val,
                'status': f"0x{status_byte:02X}",
                'flags': flags_str,
                'status bits': flags_str
            })

            self._byte_count = 0
            self._mosi_bytes, self._miso_bytes = [], []
            return res