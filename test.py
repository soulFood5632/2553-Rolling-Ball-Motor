from control.orientation.quaternion import MARG, generate_sweep_quaternions
from control.orientation.viewer import Viewer
from control.orientation.bluetooth import IMUClient, IMUData

import asyncio
import numpy as np

import logging 
import json
import time

# logging.basicConfig(level=logging.INFO)


logger = logging.getLogger(__name__)




async def main():
    ble_client = IMUClient()
    
    task = asyncio.create_task(ble_client.run())
    
    Q = np.array([1., 0., 0., 0.,])
    last_entry = None
    
    with Viewer() as viewer:
        
        while True:
            entry = await ble_client.queue.get()
            
            if last_entry is None:
                last_entry = entry.timestamp_ms
                continue
            
            newQ = MARG().update(
                Q,
                gyro=np.radians(np.array(entry.gyr)),
                acc=np.array(entry.acc),
                mag=np.array(entry.mag),
                dt=(entry.timestamp_ms - last_entry)/1000
            )
            
            
            Q = newQ
            
            print(entry.timestamp_ms - last_entry)
            
            last_entry = entry.timestamp_ms
            
            viewer.update_orientation(np.array([newQ[1], newQ[2], newQ[3], newQ[0]]))
            
async def data_collect():
    ble_client = IMUClient()
    
    task = asyncio.create_task(ble_client.run())
    
    Q = np.array([1., 0., 0., 0.,])
    data: list[IMUData] = []
    last_entry = None
    
    start_time = time.time()
        
    while True:
        entry = await ble_client.queue.get()
        data.append(entry)
        if time.time() - start_time >= 5:
            break
                
            
    with open(f"imu_data_NEW_{len(data)}_{time.time()}.json", "w") as f:
        json.dump([x.to_dict() for x in data], f)
            


        
        
      

            
if __name__ == "__main__":
    asyncio.run(data_collect())

