__author__ = "Mário Antunes"
__version__ = "1.1.0"
__email__ = "mario.antunes@ua.pt"
__status__ = "Development"

import unittest
from server.logic import Frogger, Obstacle

class TestRelativeWrap(unittest.TestCase):
    def test_single_obstacle_wrap(self):
        """Ensure a single obstacle wraps correctly and doesn't stutter."""
        game = Frogger(width=11)
        # Create a custom lane with one East-moving obstacle
        obs = Obstacle(0.0, 1, 1.0, 1.0, "car", lane_spacing=15.0)
        game.obstacles = [obs]
        
        # Advance until it should wrap (width=11, speed=1, dt=12)
        game.update(12.0)
        
        # It should have wrapped: 12.0 - 15.0 = -3.0
        self.assertLess(obs.x, 0, "Obstacle should wrap to negative x when moving East")
        self.assertEqual(obs.x, -3.0)

    def test_spacing_preservation(self):
        """Ensure distance between obstacles is preserved after wrapping."""
        game = Frogger(width=11)
        spacing = 5.0
        # Two obstacles moving East
        obs1 = Obstacle(0.0, 1, 1.0, 1.0, "car", lane_spacing=spacing)
        obs2 = Obstacle(spacing, 1, 1.0, 1.0, "car", lane_spacing=spacing)
        game.obstacles = [obs1, obs2]
        
        # Train length = spacing * 2 = 10.0
        # Move until obs2 wraps: obs2 starts at 5.0, needs to reach 11.0. Delta = 6.1
        game.update(6.1)
        
        # obs2: 11.1 -> 11.1 - 10.0 = 1.1
        # obs1: 6.1
        # Distance: 6.1 - 1.1 = 5.0 (Preserved!)
        self.assertAlmostEqual(obs1.x - obs2.x, spacing, places=5)

    def test_anti_popping_visuals(self):
        """Ensure obstacles are fully off-screen before reappearing."""
        game = Frogger(width=11)
        # Use a wide obstacle to test edge
        width = 2.0
        obs = Obstacle(0.0, 1, width, 1.0, "car", lane_spacing=15.0)
        game.obstacles = [obs]
        
        # Move until just wrapped
        game.update(11.1)
        
        # Position should be -3.9. Right edge: -3.9 + 2.0 = -1.9
        # Right edge must be <= 0 to be invisible
        self.assertLessEqual(obs.x + obs.width, 0, "Obstacle should be fully off-screen after wrapping")

    def test_no_ghost_collision_east(self):
        """Ensure no ghost collisions occur for East-moving off-screen obstacles."""
        game = Frogger(width=11)
        obs = Obstacle(0.0, 1, 2.0, 1.0, "car", lane_spacing=15.0)
        game.obstacles = [obs]
        
        # Move until just wrapped: starts at 0.0, needs to reach > 11.0. Delta = 11.1
        game.update(11.1)
        
        # Place frog at y=1, x=8.0 (should not collide with any obstacle)
        game.frog_y = 1
        game.frog_x = 8.0
        game.lives = 3
        
        # Check collision
        game.update(0.0)
        self.assertEqual(game.lives, 3, "Frog should not collide with off-screen wrapped obstacles moving East")

    def test_no_ghost_collision_west(self):
        """Ensure no ghost collisions occur for West-moving off-screen obstacles."""
        game = Frogger(width=11)
        obs = Obstacle(9.0, 1, 2.0, -1.0, "car", lane_spacing=15.0)
        game.obstacles = [obs]
        
        # Move until just wrapped: starts at 9.0, needs to reach < -2.0. Delta = 11.1
        game.update(11.1)
        
        # Place frog at y=1, x=2.0 (should not collide with any obstacle)
        game.frog_y = 1
        game.frog_x = 2.0
        game.lives = 3
        
        # Check collision
        game.update(0.0)
        self.assertEqual(game.lives, 3, "Frog should not collide with off-screen wrapped obstacles moving West")

    def test_collision_with_lanes_cache(self):
        """Ensure the _lanes cache still triggers collisions correctly."""
        game = Frogger()
        # Force frog into a collision
        game.frog_y = 1
        game.frog_x = 5.0
        # Place obstacle exactly at 5.0 in lane 1
        obs = Obstacle(5.0, 1, 1.0, 0.0, "car")
        game.obstacles = [obs]
        
        game.update(0.1)
        self.assertEqual(game.lives, 2, "Frog should die on collision using _lanes cache")

if __name__ == "__main__":
    unittest.main()
