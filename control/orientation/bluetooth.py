import asyncio
import struct
from dataclasses import dataclass, asdict
from bleak import BleakClient, BleakScanner
import uuid

import logging

logger = logging.getLogger(__name__)

# -------------------------------
# Shared Data Contract (IMUData_t)
# -------------------------------

@dataclass
class IMUData:
    timestamp_ms: int
    acc: tuple[float, float, float]
    gyr: tuple[float, float, float]
    mag: tuple[float, float, float]
    temp: float

    @classmethod
    def from_bytes(cls, data: bytes) -> "IMUData":
        """Decode binary payload from ESP32 into IMUData."""
        # Matches the packed C struct layout (uint32 + 10 floats)
        fmt = "<I10f"  # little-endian, uint32_t + 10 floats
        unpacked = struct.unpack(fmt, data)
        return cls(
            timestamp_ms=unpacked[0],
            acc=unpacked[1:4],
            gyr=unpacked[4:7],
            mag=unpacked[7:10],
            temp=unpacked[10],
        )
        
    def to_dict(self):
        d = asdict(self)
        # Convert tuples → lists (JSON can't handle tuples)
        d["acc"] = list(self.acc)
        d["gyr"] = list(self.gyr)
        d["mag"] = list(self.mag)
        return d
        

        


# -------------------------------
# General BLE Client Base Class
# -------------------------------

class BLEClient:
    """A reusable BLE client base that handles connection and notifications."""

    def __init__(self, device_name: str, service_uuid: str, char_uuid: str):
        self.device_name = device_name
        self.service_uuid = service_uuid
        self.char_uuid = char_uuid
        self.client: BleakClient | None = None
        self.connected = False

    async def connect(self):
        logger.info(f"🔍 Scanning for BLE device '{self.device_name}'...")
        device = await BleakScanner.find_device_by_name(self.device_name, timeout=10.0)
        if not device:
            raise RuntimeError(f"Device '{self.device_name}' not found.")
        logger.info(f"✅ Found {device.address}, connecting...")

        self.client = BleakClient(device)
        await self.client.connect()
        self.connected = True
        logger.info(f"✅ Connected to {self.device_name}")

    async def disconnect(self):
        if self.client and self.client.is_connected:
            await self.client.disconnect()
            self.connected = False
            logger.info(f"🔌 Disconnected from {self.device_name}")

    async def start_notifications(self, callback):
        if not self.client:
            raise RuntimeError("Client not connected.")
        await self.client.start_notify(self.char_uuid, callback)
        logger.info("📡 Notifications started.")

    async def stop_notifications(self):
        if self.client:
            await self.client.stop_notify(self.char_uuid)
            logger.info("⛔ Notifications stopped.")


# -------------------------------
# IMU BLE Client
# -------------------------------

class IMUClient(BLEClient):
    """Specialized BLE client for IMU data stream."""

    def __init__(self, device_name: str = "ESP32_IMU", *, service_uuid: str | None = None, char_uuid: str | None = None):
        
        unwrapped_char_uuid: str = char_uuid if char_uuid is not None else "abcdef12-3456-789a-bcde-f0123456789a"
        unwrapped_service_uuid: str = service_uuid if service_uuid is not None else "12345678-1234-5678-1234-56789abcdef0"
        
        super().__init__(
            device_name=device_name,
            service_uuid=unwrapped_service_uuid,
            char_uuid=unwrapped_char_uuid,
        )
        
        self.queue: asyncio.Queue[IMUData] = asyncio.Queue()

    async def handle_imu_data(self, sender: int, data: bytes):
        """Decode IMU packet and print formatted data."""
        imu_data = IMUData.from_bytes(data)
        logger.info(f"Received: [{imu_data.timestamp_ms} ms] "
              f"Acc={imu_data.acc} | Gyr={imu_data.gyr} | "
              f"Mag={imu_data.mag} | Temp={imu_data.temp:.2f}°C")
        
        await self.queue.put(imu_data)

    async def run(self):
        """Run the client, handling IMU data notifications."""
        await self.connect()
        try:
            await self.start_notifications(self.handle_imu_data)
            logger.info("🟢 Listening for IMU data (Ctrl+C to stop)...")
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("\n🛑 Stopping client...")
        finally:
            await self.stop_notifications()
            await self.disconnect()



