from control.orientation.quaternion import updateQ, generate_sweep_quaternions
from control.orientation.viewer import Viewer
from control.orientation.bluetooth import IMUClient

import asyncio
import numpy as np

import logging 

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
            
            newQ = updateQ(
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
            


        
        
      

            
if __name__ == "__main__":
    asyncio.run(main())

