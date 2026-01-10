import numpy as np
from ahrs.filters import Madgwick, AngularRate
from scipy.spatial.transform import Rotation as R
import time



class CorrectionAlgorithm():
    @classmethod
    def name(cls) -> str: ...
        
    def update(
        self,
        currentQ: np.ndarray,
        gyro: np.ndarray,
        acc: np.ndarray,
        mag: np.ndarray,
        dt: float
    ) -> np.ndarray: ...
    
class MARG(CorrectionAlgorithm):
    def __init__(self, gain=3) -> None:
        self.mg = Madgwick(gain=gain)
        
    @classmethod
    def name(cls):
        return "MARG"
    

    def update(
        self,
        currentQ: np.ndarray,
        gyro: np.ndarray,
        acc: np.ndarray,
        mag: np.ndarray,
        dt: float
    ):
        
        newQ = self.mg.updateMARG(
            currentQ,
            gyr=gyro,
            acc=acc,
            mag=mag,
            dt=dt,
        )

        return newQ
    
class MARGWithReset(CorrectionAlgorithm):
    def __init__(self, gain=3) -> None:
        self.mg = Madgwick(gain=gain)
        
    @classmethod
    def name(cls):
        return "MARG With Reset"
    

    def update(
        self,
        currentQ: np.ndarray,
        gyro: np.ndarray,
        acc: np.ndarray,
        mag: np.ndarray,
        dt: float
    ):
        
        newQ = self.mg.updateMARG(
            currentQ,
            gyr=gyro,
            acc=acc,
            mag=mag,
            dt=dt,
        )

        return newQ
    
    
class AG(CorrectionAlgorithm):
    
    def __init__(self, gain=3) -> None:
        self.mg = Madgwick(gain=gain)
    
    @classmethod
    def name(cls):
        return "AG"
    
    def update(
        self,
        currentQ: np.ndarray,
        gyro: np.ndarray,
        acc: np.ndarray,
        mag: np.ndarray,
        dt: float
    ):
        
        newQ = self.mg.updateIMU(
            currentQ,
            gyr=gyro,
            acc=acc,
            dt=dt,
        )

        return newQ
    
class G(CorrectionAlgorithm):
    
    def __init__(self) -> None:
        self.ar = AngularRate()
    
    @classmethod
    def name(cls):
        return "G"
    
    def update(
        self,
        currentQ: np.ndarray,
        gyro: np.ndarray,
        acc: np.ndarray,
        mag: np.ndarray,
        dt: float
    ):
        
        newQ = self.ar.update(
            currentQ,
            gyr=gyro,
            dt=dt,
        )

        return newQ
    
class Dumb(CorrectionAlgorithm):
    
    
    
    @classmethod
    def name(cls):
        return "Dumb"
    
    def update(
        self,
        currentQ: np.ndarray,
        gyro: np.ndarray,
        acc: np.ndarray,
        mag: np.ndarray,
        dt: float
    ):
        
        return currentQ








# ---- Generate random quaternion sequence ----
def generate_sweep_quaternions(axis='z', num_frames=1000, num_sweeps=5):
    """
    Generate a sequence of quaternions representing continuous rotation sweeps
    about a given axis.
    
    Parameters:
        axis (str or np.ndarray): 'x', 'y', 'z', or custom 3D vector (normalized automatically)
        num_frames (int): number of total frames (samples)
        num_sweeps (int): number of full 360° rotations to complete
    Returns:
        np.ndarray: shape (num_frames, 4), each row is [x, y, z, w]
    """
    # normalize axis
    if isinstance(axis, str):
        axis_map = {'x': np.array([1, 0, 0]),
                    'y': np.array([0, 1, 0]),
                    'z': np.array([0, 0, 1])}
        axis = axis_map[axis.lower()]
    axis = np.array(axis) / np.linalg.norm(axis)

    # angles for full sweeps
    angles = np.linspace(0, 2 * np.pi * num_sweeps, num_frames)

    # create quaternions from axis-angle
    rotations = R.from_rotvec(np.outer(angles, axis))
    return rotations.as_quat()  # (x, y, z, w)

quaternions = generate_sweep_quaternions()
