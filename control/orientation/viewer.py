import numpy as np
import pyvista as pv
from scipy.spatial.transform import Rotation as R



class Viewer:
    def __init__(self, sphere_radius: int = 1, arrow_length: int = 3) -> None:
        # ---- Create the sphere mesh ----
        sphere = pv.Sphere(radius=sphere_radius, theta_resolution=60, phi_resolution=60)

        # ---- Setup PyVista plotter ----
        self.plotter = pv.Plotter(window_size=[800, 600])
        self.sphere_actor = self.plotter.add_mesh(sphere, color='royalblue', smooth_shading=True)

        arrow_length = 3

        arrow_x = pv.Arrow(start=(0, 0, 0), direction=(1, 0, 0), scale=arrow_length)
        arrow_y = pv.Arrow(start=(0, 0, 0), direction=(0, 1, 0), scale=arrow_length)
        arrow_z = pv.Arrow(start=(0, 0, 0), direction=(0, 0, 1), scale=arrow_length)

        self.arrow_actor_x = self.plotter.add_mesh(arrow_x, color='red', name='x_axis')
        self.arrow_actor_y = self.plotter.add_mesh(arrow_y, color='green', name='y_axis')
        self.arrow_actor_z = self.plotter.add_mesh(arrow_z, color='blue', name='z_axis')


        self.plotter.set_background('white')
        self.plotter.enable_eye_dome_lighting()
        self.plotter.show_axes()
        self._has_started = False
        
    def start(self):
        self._has_started = True
        self.plotter.show(interactive_update=True, auto_close=False)
        
    def __enter__(self):
        self.start()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.plotter.close()
        
    def update_orientation(self, q):
        if not self._has_started:
            raise RuntimeError("Didn't start the viewer. Nice work dumbass. Run `start` or use `with`")
        
        r = R.from_quat(q)
        rot_mat = r.as_matrix()

        transform = np.eye(4)
        transform[:3, :3] = rot_mat

        # Apply to all objects
        for a in (self.sphere_actor, self.arrow_actor_x, self.arrow_actor_y, self.arrow_actor_z):
            a.user_matrix = transform

        self.plotter.update()     # redraw it 

        




    
    
    



    

        
    
        