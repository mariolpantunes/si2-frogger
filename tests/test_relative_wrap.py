__author__ = "Mário Antunes"
__version__ = "1.1.0"
__email__ = "mario.antunes@ua.pt"
__status__ = "Development"

import unittest
from server.logic import Frogger, Obstacle

class TestRelativeWrapStability(unittest.TestCase):
    def setUp(self):
        self.game = Frogger(width=11, height=9)
        self.game.reset_game()

    def test_wrap_right_collision(self):
        """Test that an obstacle wrapping around the right edge collides correctly on the left."""
        # Frog at x=0 -> frog_left=0.1, frog_right=0.9
        self.game.frog_x = 0.0
        self.game.frog_y = 1
        
        # Obstacle at x=10.5, width=2.0 -> wraps to [0, 1.5]
        obs = Obstacle(x=10.5, y=1, width=2.0, speed=1.0, type="car", variant="large_slow", lane_spacing=20.0)
        self.game.obstacles = [obs]
        
        # This should trigger overlap_wrap_right: (10.5 < 11) & (12.5 > 11) & (1.5 > 0.1)
        self.game.update(0.1)
        self.assertTrue(self.game.lives < 3, "Frog should have died from wrap-right collision")

    def test_wrap_left_collision(self):
        """Test that an obstacle wrapping around the left edge collides correctly on the right."""
        # Frog at x=10 -> frog_left=10.1, frog_right=10.9
        self.game.frog_x = 10.0
        self.game.frog_y = 1
        
        # Obstacle at x=-0.5, width=2.0 -> wraps to [10.5, 12.5]
        obs = Obstacle(x=-0.5, y=1, width=2.0, speed=-1.0, type="car", variant="large_slow", lane_spacing=20.0)
        self.game.obstacles = [obs]
        
        # This should trigger overlap_wrap_left: (-0.5 < 0) & (1.5 > 0) & (11 - 0.5 < 10.9)
        # 10.5 < 10.9 is True.
        self.game.update(0.1)
        self.assertTrue(self.game.lives < 3, "Frog should have died from wrap-left collision")

    def test_no_ghost_collisions(self):
        """Test that obstacles far outside the screen do not cause collisions."""
        self.game.frog_x = 5.0
        self.game.frog_y = 1
        
        # Obstacle far to the right
        obs_right = Obstacle(x=100.0, y=1, width=2.0, speed=1.0, type="car", variant="large_slow", lane_spacing=20.0)
        self.game.obstacles = [obs_right]
        self.game.update(0.1)
        self.assertEqual(self.game.lives, 3, "Ghost collision from far-right obstacle")
        
        # Obstacle far to the left
        obs_left = Obstacle(x=-100.0, y=1, width=2.0, speed=-1.0, type="car", variant="large_slow", lane_spacing=20.0)
        self.game.obstacles = [obs_left]
        self.game.update(0.1)
        self.assertEqual(self.game.lives, 3, "Ghost collision from far-left obstacle")

    def test_wrap_boundary_stability(self):
        """Test that obstacles wrap and maintain relative spacing without drifting."""
        # Set up a lane with two obstacles
        obs1 = Obstacle(x=1.0, y=1, width=1.0, speed=1.0, type="car", variant="small_fast", lane_spacing=10.0)
        obs2 = Obstacle(x=6.0, y=1, width=1.0, speed=1.0, type="car", variant="small_fast", lane_spacing=10.0)
        self.game.obstacles = [obs1, obs2]
        
        initial_dist = obs2.x - obs1.x
        
        # Advance until they wrap multiple times
        for _ in range(1000):
            self.game.update(0.1)
            
        final_dist = (obs2.x - obs1.x) % 10.0 # Use modulo because they might be in different wrap cycles
        self.assertAlmostEqual(final_dist, initial_dist, places=5, msg="Obstacles drifted apart after wrapping")

if __name__ == "__main__":
    unittest.main()
