"""
3D Sphere Orientation Viewer with Markers
Uses PyQt6 for UI and PyVista for 3D rendering

Install requirements:
pip install PyQt6 pyvista numpy
"""

import sys
import numpy as np
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QGroupBox)
from PyQt6.QtCore import QTimer, Qt
from pyvistaqt import QtInteractor
import pyvista as pv


class SphereOrientationViewer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("3D Sphere Orientation Viewer")
        self.setGeometry(100, 100, 1200, 800)
        
        # State variables
        self.rotation = [0, 0, 0]  # Roll, pitch, yaw in degrees
        self.markers = []  # List of marker data
        self.marker_actors = []  # VTK actors for markers
        
        self.setup_ui()
        self.setup_3d_scene()
        
        # Simulate data updates (replace with your Bluetooth callback)
        self.timer = QTimer()
        self.timer.timeout.connect(self.simulate_data_update)
        
    def setup_ui(self):
        """Create the UI layout"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        
        # Left side: 3D view
        self.plotter = QtInteractor(central_widget)
        main_layout.addWidget(self.plotter.interactor, stretch=3)
        
        # Right side: Controls and data
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # Orientation data group
        orientation_group = QGroupBox("Orientation Data")
        orientation_layout = QVBoxLayout()
        self.roll_label = QLabel("Roll: 0.0°")
        self.pitch_label = QLabel("Pitch: 0.0°")
        self.yaw_label = QLabel("Yaw: 0.0°")
        orientation_layout.addWidget(self.roll_label)
        orientation_layout.addWidget(self.pitch_label)
        orientation_layout.addWidget(self.yaw_label)
        orientation_group.setLayout(orientation_layout)
        right_layout.addWidget(orientation_group)
        
        # Marker info group
        marker_group = QGroupBox("Marker Information")
        marker_layout = QVBoxLayout()
        self.marker_count_label = QLabel("Markers: 0")
        marker_layout.addWidget(self.marker_count_label)
        marker_group.setLayout(marker_layout)
        right_layout.addWidget(marker_group)
        
        # Control buttons
        button_layout = QVBoxLayout()
        
        self.start_btn = QPushButton("Start Simulation")
        self.start_btn.clicked.connect(self.start_simulation)
        button_layout.addWidget(self.start_btn)
        
        self.stop_btn = QPushButton("Stop Simulation")
        self.stop_btn.clicked.connect(self.stop_simulation)
        self.stop_btn.setEnabled(False)
        button_layout.addWidget(self.stop_btn)
        
        self.reset_btn = QPushButton("Reset View")
        self.reset_btn.clicked.connect(self.reset_view)
        button_layout.addWidget(self.reset_btn)
        
        self.add_marker_btn = QPushButton("Add Random Marker")
        self.add_marker_btn.clicked.connect(self.add_random_marker)
        button_layout.addWidget(self.add_marker_btn)
        
        right_layout.addLayout(button_layout)
        right_layout.addStretch()
        
        main_layout.addWidget(right_panel, stretch=1)
        
    def setup_3d_scene(self):
        """Initialize the 3D scene with sphere"""
        # Create sphere
        self.sphere = pv.Sphere(radius=1.0, theta_resolution=30, phi_resolution=30)
        self.sphere_actor = self.plotter.add_mesh(
            self.sphere, 
            color='lightblue', 
            opacity=0.8,
            show_edges=True
        )
        
        # Add coordinate axes
        self.plotter.add_axes()
        
        # Set camera position
        self.plotter.camera_position = [(3, 3, 3), (0, 0, 0), (0, 0, 1)]
        self.plotter.set_background('white')
        
    def update_sphere_orientation_quaternion(self, w, x, y, z):
        """
        Update sphere orientation based on quaternion
        
        Parameters:
        - w, x, y, z: quaternion components (scalar-first convention)
        
        Note: Quaternion should be normalized (w² + x² + y² + z² = 1)
        """
        # Normalize quaternion (just in case)
        norm = np.sqrt(w*w + x*x + y*y + z*z)
        w, x, y, z = w/norm, x/norm, y/norm, z/norm
        
        # Create rotation matrix from quaternion
        rotation_matrix = self._quaternion_to_rotation_matrix(w, x, y, z)
        
        # Convert to Euler angles for display
        roll, pitch, yaw = self._rotation_matrix_to_euler(rotation_matrix)
        self.rotation = [np.degrees(roll), np.degrees(pitch), np.degrees(yaw)]
        
        # Apply rotation to sphere
        rotated_sphere = self.sphere.copy()
        rotated_sphere.points = (rotation_matrix @ self.sphere.points.T).T
        
        # Update the mesh
        self.plotter.update_coordinates(rotated_sphere.points, mesh=self.sphere_actor)
        
        # Update markers
        self.update_markers(rotation_matrix)
        
        # Update labels
        self.roll_label.setText(f"Roll: {self.rotation[0]:.1f}°")
        self.pitch_label.setText(f"Pitch: {self.rotation[1]:.1f}°")
        self.yaw_label.setText(f"Yaw: {self.rotation[2]:.1f}°")
        
    def update_markers(self, rotation_matrix):
        """Update marker positions based on sphere rotation"""
        for i, marker_data in enumerate(self.markers):
            # Rotate marker position
            rotated_pos = rotation_matrix @ marker_data['original_pos']
            
            # Update marker sphere position
            marker_sphere = pv.Sphere(radius=0.1, center=rotated_pos)
            self.plotter.update_coordinates(
                marker_sphere.points, 
                mesh=self.marker_actors[i]
            )
    
    def add_marker(self, theta, phi, color='red'):
        """
        Add a marker to the sphere at specified spherical coordinates
        
        Parameters:
        - theta: azimuthal angle (0 to 2π)
        - phi: polar angle (0 to π)
        - color: marker color
        """
        # Convert spherical to Cartesian coordinates
        x = np.sin(phi) * np.cos(theta)
        y = np.sin(phi) * np.sin(theta)
        z = np.cos(phi)
        position = np.array([x, y, z])
        
        # Create marker sphere
        marker_sphere = pv.Sphere(radius=0.1, center=position)
        marker_actor = self.plotter.add_mesh(marker_sphere, color=color)
        
        # Store marker data
        self.markers.append({
            'original_pos': position,
            'theta': theta,
            'phi': phi,
            'color': color
        })
        self.marker_actors.append(marker_actor)
        
        self.marker_count_label.setText(f"Markers: {len(self.markers)}")
        
    def add_random_marker(self):
        """Add a marker at a random position"""
        theta = np.random.uniform(0, 2 * np.pi)
        phi = np.random.uniform(0, np.pi)
        colors = ['red', 'green', 'blue', 'yellow', 'magenta', 'cyan']
        color = np.random.choice(colors)
        self.add_marker(theta, phi, color)
        
    def _quaternion_to_rotation_matrix(self, w, x, y, z):
        """
        Convert quaternion to rotation matrix
        Uses scalar-first convention: q = w + xi + yj + zk
        """
        return np.array([
            [1 - 2*(y*y + z*z),     2*(x*y - w*z),     2*(x*z + w*y)],
            [    2*(x*y + w*z), 1 - 2*(x*x + z*z),     2*(y*z - w*x)],
            [    2*(x*z - w*y),     2*(y*z + w*x), 1 - 2*(x*x + y*y)]
        ])
    
    def _rotation_matrix_to_euler(self, R):
        """
        Convert rotation matrix to Euler angles (roll, pitch, yaw)
        Returns angles in radians
        """
        # Check for gimbal lock
        sy = np.sqrt(R[0,0]**2 + R[1,0]**2)
        
        singular = sy < 1e-6
        
        if not singular:
            roll = np.arctan2(R[2,1], R[2,2])
            pitch = np.arctan2(-R[2,0], sy)
            yaw = np.arctan2(R[1,0], R[0,0])
        else:
            roll = np.arctan2(-R[1,2], R[1,1])
            pitch = np.arctan2(-R[2,0], sy)
            yaw = 0
        
        return roll, pitch, yaw
    
    def _euler_to_rotation_matrix(self, roll, pitch, yaw):
        """Convert Euler angles to rotation matrix"""
        # Rotation around X axis (roll)
        Rx = np.array([
            [1, 0, 0],
            [0, np.cos(roll), -np.sin(roll)],
            [0, np.sin(roll), np.cos(roll)]
        ])
        
        # Rotation around Y axis (pitch)
        Ry = np.array([
            [np.cos(pitch), 0, np.sin(pitch)],
            [0, 1, 0],
            [-np.sin(pitch), 0, np.cos(pitch)]
        ])
        
        # Rotation around Z axis (yaw)
        Rz = np.array([
            [np.cos(yaw), -np.sin(yaw), 0],
            [np.sin(yaw), np.cos(yaw), 0],
            [0, 0, 1]
        ])
        
        # Combined rotation: Rz * Ry * Rx
        return Rz @ Ry @ Rx
    
    def simulate_data_update(self):
        """Simulate incoming quaternion data from Bluetooth - replace with actual callback"""
        # Simulate smooth rotation using quaternions
        t = self.timer.interval() * self.timer.isActive() / 1000.0
        angle = t * 0.5
        
        # Create a quaternion for rotation around arbitrary axis
        axis = np.array([0.3, 0.5, 0.8])
        axis = axis / np.linalg.norm(axis)
        
        w = np.cos(angle / 2)
        x = axis[0] * np.sin(angle / 2)
        y = axis[1] * np.sin(angle / 2)
        z = axis[2] * np.sin(angle / 2)
        
        self.update_sphere_orientation_quaternion(w, x, y, z)
        
    def start_simulation(self):
        """Start the simulation timer"""
        self.timer.start(50)  # Update every 50ms (20 FPS)
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        
    def stop_simulation(self):
        """Stop the simulation timer"""
        self.timer.stop()
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        
    def reset_view(self):
        """Reset the camera view"""
        self.plotter.camera_position = [(3, 3, 3), (0, 0, 0), (0, 0, 1)]
        self.plotter.reset_camera()


def main():
    app = QApplication(sys.argv)
    
    viewer = SphereOrientationViewer()
    
    # Add some initial markers
    viewer.add_marker(0, np.pi/2, 'red')  # Equator, front
    viewer.add_marker(np.pi/2, np.pi/2, 'green')  # Equator, right
    viewer.add_marker(0, 0, 'blue')  # North pole
    
    viewer.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()

        




    
    
    



    

        
    
        