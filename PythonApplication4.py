import curses
import random
import time

# --- Configuration ---
SCREEN_WIDTH = 60
SCREEN_HEIGHT = 20
CAR_CHAR = '^'
OBSTACLE_CHAR = '#'
ROAD_CHAR = '|'

def draw_road(stdscr, max_y, max_x):
    """Draws the fixed road boundaries."""
    road_x_left = max_x // 2 - SCREEN_WIDTH // 2
    road_x_right = max_x // 2 + SCREEN_WIDTH // 2
    
    for y in range(max_y):
        # Draw left road boundary
        stdscr.addch(y, road_x_left, ROAD_CHAR)
        # Draw right road boundary
        stdscr.addch(y, road_x_right, ROAD_CHAR)

def game_loop(stdscr):
    # Setup the screen
    curses.curs_set(0)  # Hide the cursor
    stdscr.nodelay(1)   # Non-blocking input
    stdscr.timeout(100) # Wait 100ms for input, then continue
    
    max_y, max_x = stdscr.getmaxyx()
    
    # Check if terminal is too small
    if max_x < SCREEN_WIDTH + 2 or max_y < SCREEN_HEIGHT + 2:
        raise Exception("Terminal window is too small! Please resize.")

    # Calculate game area boundaries
    road_start_x = max_x // 2 - SCREEN_WIDTH // 2 + 1
    road_end_x = max_x // 2 + SCREEN_WIDTH // 2 - 1
    
    # --- Game State ---
    player_x = (road_start_x + road_end_x) // 2
    player_y = max_y - 2
    score = 0
    game_over = False
    
    # Obstacles: list of (y, x) tuples
    obstacles = []
    
    # Speed control (lower is faster)
    obstacle_speed_delay = 0.2 
    last_obstacle_move_time = time.time()
    
    # --- Main Game Loop ---
    while not game_over:
        stdscr.clear()
        
        # 1. Handle Input (Movement)
        key = stdscr.getch()
        
        if key == curses.KEY_LEFT or key == ord('a'):
            # Check for left road boundary
            if player_x > road_start_x:
                player_x -= 1
        elif key == curses.KEY_RIGHT or key == ord('d'):
            # Check for right road boundary
            if player_x < road_end_x:
                player_x += 1
        elif key == ord('q'):
            break # Quit the game
            
        # 2. Update Obstacles (Movement and Generation)
        current_time = time.time()
        
        if current_time - last_obstacle_move_time >= obstacle_speed_delay:
            # Move existing obstacles down
            new_obstacles = []
            for obs_y, obs_x in obstacles:
                if obs_y < max_y - 1:
                    new_obstacles.append((obs_y + 1, obs_x))
                else:
                    # Obstacle went off screen, increment score
                    score += 1
            obstacles = new_obstacles
            
            # Randomly generate a new obstacle at the top
            if random.random() < 0.3: # 30% chance to spawn
                new_obs_x = random.randint(road_start_x, road_end_x)
                obstacles.append((0, new_obs_x))
            
            last_obstacle_move_time = current_time

            # Increase difficulty
            if score > 0 and score % 10 == 0:
                obstacle_speed_delay = max(0.05, obstacle_speed_delay * 0.9)
        
        # 3. Collision Check
        for obs_y, obs_x in obstacles:
            if obs_y == player_y and obs_x == player_x:
                game_over = True
                break
        
        # 4. Drawing
        draw_road(stdscr, max_y, max_x)
        
        # Draw car
        stdscr.addch(player_y, player_x, CAR_CHAR)
        
        # Draw obstacles
        for obs_y, obs_x in obstacles:
            try:
                stdscr.addch(obs_y, obs_x, OBSTACLE_CHAR)
            except curses.error:
                # Catch error if trying to draw outside terminal bounds
                pass
        
        # Display Score
        stdscr.addstr(1, 2, f"Score: {score}")
        stdscr.addstr(2, 2, f"Speed: {1/obstacle_speed_delay:.1f}x")
        
        stdscr.refresh()
        
    # --- Game Over Screen ---
    stdscr.clear()
    stdscr.addstr(max_y // 2 - 1, max_x // 2 - 5, "GAME OVER!")
    stdscr.addstr(max_y // 2, max_x // 2 - len(f"Final Score: {score}") // 2, f"Final Score: {score}")
    stdscr.addstr(max_y // 2 + 2, max_x // 2 - 15, "Press any key to exit...")
    stdscr.refresh()
    stdscr.nodelay(0) # Block until a key is pressed
    stdscr.getch()


def main():
    try:
        # Wrapper initializes and cleans up curses
        curses.wrapper(game_loop)
    except Exception as e:
        print(f"Error: {e}")
        print("Ensure your terminal window is large enough.")
        print("On Windows, you may need to run 'pip install windows-curses'.")
    print("\nGame ended. Thanks for playing!")

if __name__ == '__main__':
    main()