from abc import abstractmethod
from typing import List

import numpy as np

from dex_retargeting.robot_wrapper import RobotWrapper


class KinematicAdaptor:
    def __init__(self, robot: RobotWrapper, target_joint_names: List[str]):
        self.robot = robot
        self.target_joint_names = target_joint_names

        # Index mapping
        self.idx_pin2target = np.array(
            [robot.get_joint_index(n) for n in target_joint_names]
        )

    @abstractmethod
    def forward_qpos(self, qpos: np.ndarray) -> np.ndarray:
        """
        Adapt the joint position for different kinematics constraints.
        Note that the joint order of this qpos is consistent with pinocchio
        Args:
            qpos: the pinocchio qpos

        Returns: the adapted qpos with the same shape as input

        """
        pass

    @abstractmethod
    def backward_jacobian(self, jacobian: np.ndarray) -> np.ndarray:
        """
        Adapt the jacobian for different kinematics applications.
        Note that the joint order of this Jacobian is consistent with pinocchio
        Args:
            jacobian: the original jacobian

        Returns: the adapted jacobian with the same shape as input

        """
        pass


class MimicJointKinematicAdaptor(KinematicAdaptor):

    def __init__(self, robot: RobotWrapper, target_joint_names: List[str],
        source_joint_names: List[str], mimic_joint_names: List[str],
        multipliers: List[float], offsets: List[float]):
        """TODO: Implement this function"""
        # Call parent constructor
        super().__init__(robot, target_joint_names)
        
        # Store the parameters
        self.source_joint_names = source_joint_names
        self.mimic_joint_names = mimic_joint_names
        self.multipliers = np.array(multipliers)
        self.offsets = np.array(offsets)
        
        # Create index mappings for source and mimic joints
        self.idx_source = np.array([robot.get_joint_index(n) for n in source_joint_names])
        self.idx_mimic = np.array([robot.get_joint_index(n) for n in mimic_joint_names])

    def forward_qpos(self, pin_qpos: np.ndarray) ->np.ndarray:
        """TODO: Implement this function"""
        # Extract source joint positions
        source_qpos = pin_qpos[self.idx_source]
        
        # Apply mimic transformation: mimic = source * multiplier + offset
        mimic_qpos = source_qpos * self.multipliers + self.offsets
        
        # Copy the original qpos and replace mimic joint positions
        adapted_qpos = pin_qpos.copy()
        adapted_qpos[self.idx_mimic] = mimic_qpos
        
        return adapted_qpos

    def backward_jacobian(self, jacobian: np.ndarray) ->np.ndarray:
        """TODO: Implement this function"""
        # Copy the original jacobian
        adapted_jacobian = jacobian.copy()
        
        # Apply chain rule: d(mimic)/d(source) = multiplier
        # So we multiply the jacobian columns for mimic joints by their multipliers
        for i, idx in enumerate(self.idx_mimic):
            adapted_jacobian[:, idx] *= self.multipliers[i]
        
        return adapted_jacobian
