# Copyright 2025 Robert Bosch GmbH. All rights reserved.
# ... (保留原有的版權聲明)

import can
import time
from udsoncan.client import Client
from python_isotp_adapter import ISOTP_PARAMS, PythonIsoTpAdapter
import timings
import threading
import argparse
from udsoncan import Request
from udsoncan.services import InputOutputControlByIdentifier


def run_uds_sequence(client):
    # --- 診斷會話管理 (Diagnostic Session Control) ---

    # 切換至預設會話 (Default Session 0x01)：將 ECU 狀態重置為標準運行模式
    response = client.change_session(newsession=0x01)
    print(f"Default Session Response: {response}")
    time.sleep(0.2)

    # 切換至擴展會話 (Extended Session 0x03)：允許執行更多進階診斷功能
    response = client.change_session(newsession=0x03)
    print(f"Extended Session Response: {response}")
    time.sleep(0.2)

    # --- 安全訪問流程 (Security Access) ---

    # 請求安全種子 (Request Seed 0x41)：從 ECU 獲取隨機種子以進行身份驗證
    response = client.request_seed(level=0x41)
    print(f"RequestSeed_BoschProd_Request Response: {response}")
    time.sleep(0.2)

    # 發送安全金鑰 (Send Key 0x42)：傳送計算後的金鑰以解鎖 ECU 的安全限制 (此處使用範例 FF 金鑰)
    response = client.send_key(level=0x42, key=bytes([0xFF] * 0x40))
    print(f"SendKey_BoschProd_Send Response: {response}")
    time.sleep(0.2)

    # --- 進階安全與保護會話 ---

    # 切換至受保護會話 (Protected Session 0x40)：進入特定於供應商的高權限模式
    response = client.change_session(newsession=0x40)
    print(f"Protected Session Response: {response}")
    time.sleep(0.2)

    # 在受保護會話下再次進行安全驗證 (重複 Seed/Key 流程以獲取最高權限)
    response = client.request_seed(level=0x41)
    print(f"RequestSeed_BoschProd_Request Response: {response}")
    time.sleep(0.2)

    response = client.send_key(level=0x42, key=bytes([0xFF] * 0x40))
    print(f"SendKey_BoschProd_Send Response: {response}")
    time.sleep(0.2)

    # --- 輸入輸出控制 (I/O Control) ---

    # 執行 I/O 控制請求：通過 DID 0x0203 控制馬達或執行器
    # 數據含義：[DID高位, DID低位, 控制參數(ShortTermAdjustment), 數值參數...]
    req = Request(service=InputOutputControlByIdentifier, data=bytes([0x02, 0x03, 0x03, 0x00, 0x64]))
    response = client.send_request(req)
    print(f"Raw InputOutputControlByIdentifier send_request Response: {response}")
    time.sleep(0.2)

    # --- 維持通訊機制 (Keep-alive) ---

    # 定義 Tester Present 發送函數：定時發送 0x3E 指令，防止 ECU 因為超時自動跳出當前會話
    def send_tester_present(client, interval=3):
        while True:
            try:
                client.tester_present()
            except Exception as e:
                print(f"Tester Present error: {e}")
            time.sleep(interval)

    # 啟動背景執行緒定時發送 Tester Present (每 3 秒一次)
    tester_present_thread = threading.Thread(target=send_tester_present, args=(client,), daemon=True)
    tester_present_thread.start()
    time.sleep(0.2)

    # 等待馬達運作一段時間
    time.sleep(5)

    # 修改馬達控制參數或設定值 (例如改變目標轉速或位置)
    req = Request(service=InputOutputControlByIdentifier, data=bytes([0x02, 0x03, 0x03, 0x01, 0xE0]))
    response = client.send_request(req)
    print(f"Raw InputOutputControlByIdentifier send_request Response: {response}")

    # 保持長時間運行或觀察
    time.sleep(10)
    exit()


def main():
    # --- 命令列參數解析 ---
    parser = argparse.ArgumentParser(description="UDS script for CAN communication")
    parser.add_argument('--caninterface', type=str, default="vector",
                        help="CAN interface type (e.g., vector, socketcan, pcan)")
    args = parser.parse_args()

    # --- CAN 匯流排配置 (根據硬體介面選擇) ---
    can_interface = args.caninterface
    if can_interface == "pcan":
        # 配置 Peak-CAN 介面
        bus = can.interface.Bus(
            interface="pcan",
            channel="PCAN_USBBUS1",
            state=can.bus.BusState.ACTIVE,
            timing=timings.BES3.CAN_FD,
        )
    elif can_interface == "vector":
        # 配置 Vector (如 VN16xx) 介面
        bus = can.interface.Bus(
            interface="vector",
            poll_interval=0.01,
            channel="0",
            timing=timings.BES3.CAN_FD,
        )
    else:
        raise ValueError(f"Unsupported CAN interface: {can_interface}")

    # --- 建立傳輸層 (ISO-TP) 與 UDS 客戶端 ---
    # 配置診斷 ID：發送 ID 0xB0，接收 ID 0xB1
    conn = PythonIsoTpAdapter(bus=bus, can_rx_id=0xB1, can_tx_id=0xB0, isotp_params=ISOTP_PARAMS)
    client = Client(conn, request_timeout=2)

    # 啟動 UDS 診斷序列
    with client:
        run_uds_sequence(client)


if __name__ == "__main__":
    main()