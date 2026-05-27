import random
#dirty filed = "X"
#clean field = " "
#robot = "A0", "A1", ...

# defined_state = {(0,0): "X", (0,1): "X", (0,2): "X", (0,3): "X",  #{(x_pos, y_pos) : "value"}
#                  (1,0): "A0", (1,1): " ", (1,2): " ", (1,3): "X",
#                  (2,0): "X", (2,1): " ", (2,2): " ", (2,3): "X",
#                  (3,0): "X", (3,1): "X", (3,2): "X", (3,3): "A1"}

defined_state_matrix = [["X", "X", "X", "X"], 
                        ["A0", " ", " ", "X"],
                        ["X", " ", " ", "X"],
                        ["X", "X", "X", "A1"]]

defined_state_matrix_2 = [[" ", "X", "A1", " "], 
                          ["X", "X", " ", "X"],
                          [" ", "A0", "X", " "],
                          ["X", " ", " ", "X"]]

defined_state_matrix_3 = [["A0", "X", " ", "A1"], 
                          [" ", " ", " ", "X"],
                          ["X", "X", " ", " "],
                          ["X", " ", "X", "X"]]

class State:
    def __init__(self, defined_positions: list[list] = None, name: str = "Room0", size_n: int = 4, number_of_robots: int = 2, init_type: str = "random") -> None:
        """Class representing state of the envioremnt.
        Args:
            defined_positions (dict, optional): Dictionary of defined positions in the environment. Defaults to None.
            size_n (int, optional): Size of the environment. Defaults to 4.
            number_of_robots (int, optional): Number of robots in the environment. Defaults to 2.
            name (str, optional): Name of the state. Defaults to "Room0"
            init_type - type of policy
       """
        self.name = name
        self.possible_actions = ["up", "down", "right", "left"] #"stay" is not move
        self.position_of_robots = {}
        self.list_of_robots = []
        self.reward = None
        if defined_positions is not None:
            if isinstance(defined_positions, list):
                self.defined_positions = defined_positions
                for row_index in range(len(self.defined_positions)):
                    for col_index in range(len(self.defined_positions[0])):
                        elem = self.defined_positions[row_index][col_index]
                        if elem != " " and elem != "X":
                            self.list_of_robots.append(elem)
                            self.position_of_robots[elem]= (row_index, col_index)

            else:
                raise ValueError("arg of class State:defined_positions should be a list[list]")
        
        else: #random generated room
            self.defined_positions = [[None for _ in range(size_n)] for _ in range(size_n)]
            if number_of_robots > (size_n * size_n) :
                raise ValueError("there is too many robots for our room")
            self.list_of_robots = [f"A{index}" for index in range(number_of_robots)]
            list_of_nolimits_field = [" ", "X"]
            random.shuffle(self.list_of_robots)

            # Initialize robot positions
            if init_type == "bottom_row":
                # Place robots in the bottom row
                for idx, robot in enumerate(self.list_of_robots):
                    self.defined_positions[size_n - 1][idx] = robot
                    self.position_of_robots[robot] = (size_n - 1, idx)
            else:
                # Place robots randomly
                for robot in self.list_of_robots:
                    while True:
                        random_row = random.randrange(size_n)
                        random_col = random.randrange(size_n)
                        if self.defined_positions[random_row][random_col] is None:
                            self.defined_positions[random_row][random_col] = robot
                            self.position_of_robots[robot] = (random_row, random_col)
                            break

            # WYPEŁNIANIE TŁA - COFNIĘTE WCIĘCIE (Wykonuje się zawsze na koniec)
            for row_index in range(size_n):
                for col_index in range(size_n):
                    if self.defined_positions[row_index][col_index] is None:
                        self.defined_positions[row_index][col_index] = random.choice(list_of_nolimits_field)

        self.calculate_reward()

        # else: #random generated room
        #     self.defined_positions = [[None for _ in range(size_n)] for _ in range(size_n)]
        #     if number_of_robots > (size_n * size_n) :
        #         raise ValueError("there is too many robots for our room")
        #     self.list_of_robots = [f"A{index}" for index in range(number_of_robots)]
        #     list_of_nolimits_field = [" ", "X"]
        #     random.shuffle(self.list_of_robots) # shuffale in random way list of robots

        #     # Initialize robot positions
        #     if init_type == "bottom_row":

        #         # Place robots in the bottom row
        #         for idx, robot in enumerate(self.list_of_robots):
        #             self.defined_positions[size_n - 1][idx] = robot
        #             self.position_of_robots[robot] = (size_n - 1, idx)

        #     else:
        #         #fill positions matrix with robots
        #         for robot in self.list_of_robots:
        #             random_row = random.randrange(size_n)
        #             random_col = random.randrange(size_n)
        #             self.defined_positions[random_row][random_col] = robot
        #             self.position_of_robots[robot] = (random_row, random_col)

        #         #fill positions matrix with nolimit values
        #         for row_index in range(size_n):
        #             for col_index in range(size_n):
        #                 if self.defined_positions[row_index][col_index] is None:
        #                     self.defined_positions[row_index][col_index] = random.choice(list_of_nolimits_field)

        # self.calculate_reward()

    def __str__(self) -> str:
        str_row = self.name + "\n"
        for row in self.defined_positions:
            for elem in row:
                if elem == "X" or elem ==" ":
                    str_row += "|" + str(elem) + " "
                else:
                    str_row += "|" + str(elem)
            str_row += "|\n"
            #print(str_row)
        return str_row


    def clear_position(self, row_index : int, col_index : int) -> None:
        self.defined_positions[row_index][col_index] = " "
    

    def check_posibility_of_move(self, new_row_index: int, new_col_index: int) -> bool:
        # 1. First, check if the new position is within the board limits (walls)
        is_within_bounds = (0 <= new_row_index < len(self.defined_positions)) and (0 <= new_col_index < len(self.defined_positions[0]))
        
        if not is_within_bounds:
            return False # Hit a wall
            
        # 2. If within bounds, check what is currently on the target field
        target_field = self.defined_positions[new_row_index][new_col_index]
        
        # If the target field contains another robot, the move is invalid
        if target_field in self.list_of_robots:
            return False # Collision with another robot
            
        return True # The field is safe to move to (it's " " or "X")
    

    def change_position_of_robot(self, robot : str, new_row : int, new_col : int) -> None:
        if robot in self.list_of_robots:
            self.defined_positions[new_row][new_col] = robot
            self.position_of_robots[robot] = (new_row, new_col)
        else:
            raise ValueError("There is no such robot to move/def change_positionf...")


    def action(self, robot : str, move : str) -> bool:
        """If robot moved there will be True if not return False
            Possible moves : "up", "down", "right", "left" """
        if robot not in self.list_of_robots:
            raise ValueError("There is no robots possible to do action")
        if move not in self.possible_actions:
            raise ValueError("There is not such possible move")
        
        robot_row, robot_col = self.position_of_robots[robot]
        
        match move:
            case "up": #"up"
                new_robot_row, new_robot_col = robot_row - 1, robot_col
            case "down": #"down"
                new_robot_row, new_robot_col = robot_row + 1, robot_col
            case "right": #"right"
                new_robot_row, new_robot_col = robot_row, robot_col + 1
            case "left": #"left"
                new_robot_row, new_robot_col = robot_row, robot_col - 1
            case _:
                raise ValueError("There is no such move")
            
        if self.check_posibility_of_move(new_row_index=new_robot_row, new_col_index=new_robot_col):

            self.clear_position(row_index=robot_row, col_index=robot_col) #clear actual postion of robot
            self.change_position_of_robot(robot=robot, new_row= new_robot_row, new_col=new_robot_col) #change position of robot
            #print(f"Robot move to field({new_robot_row, new_robot_col})")
            #print(self)
            return True
        else:
            #2print(self)
            #print(f"Robot cant move to field({new_robot_row, new_robot_col}) because of wall")
            return False


    def give_possible_moves_list(self, row_index, col_index) -> list:
        possible_moves = []
        if self.check_posibility_of_move(new_row_index= row_index - 1, new_col_index= col_index):
            possible_moves.append("up")
        if self.check_posibility_of_move(new_row_index= row_index + 1, new_col_index= col_index):
            possible_moves.append("down")
        if self.check_posibility_of_move(new_row_index= row_index, new_col_index= col_index + 1):
            possible_moves.append("right")
        if self.check_posibility_of_move(new_row_index= row_index, new_col_index= col_index - 1):
            possible_moves.append("left")
        return possible_moves

    def calculate_reward(self) -> float: #optionally add calaculations od reward to each step
        """
        Calculates global reward in range [0.0, 1.0].
        1.0 means the room is fully clean (no 'X' left).
        """
        total_fields = len(self.defined_positions) * len(self.defined_positions[0])
        dirty_fields = 0
        
        #search for dirty fields
        for row in self.defined_positions:
            for elem in row:
                if elem == "X":
                    dirty_fields += 1
        self.reward = 1.0 - (dirty_fields / total_fields)
        return self.reward
    
    
    def calculate_neighbours(self, row_index : int, col_index : int) -> dict[str : tuple[str, tuple[int, int]]]:
        """ return dict["down" : ("A0", (index_row, index_col)] """

        neighbours = {}
        #up
        new_row_index = row_index - 1
        if self.check_posibility_of_move(new_row_index=new_row_index, new_col_index=col_index):
            neighbours["up"] = (self.defined_positions[new_row_index][col_index], (new_row_index, col_index))
        else:
            neighbours["up"] = (None, (new_row_index, col_index))
        #down
        new_row_index = row_index + 1
        if self.check_posibility_of_move(new_row_index=new_row_index, new_col_index=col_index):
            neighbours["down"] = (self.defined_positions[new_row_index][col_index], (new_row_index, col_index))
        else:
            neighbours["down"] = (None, (new_row_index, col_index))
        #right
        new_col_index = col_index + 1
        if self.check_posibility_of_move(new_row_index=row_index, new_col_index=new_col_index):
            neighbours["right"] = (self.defined_positions[row_index][new_col_index], (row_index, new_col_index))
        else:
            neighbours["right"] = (None, (row_index, new_col_index))
        #left
        new_col_index = col_index - 1
        if self.check_posibility_of_move(new_row_index=row_index, new_col_index=new_col_index):
            neighbours["left"] = (self.defined_positions[row_index][new_col_index], (row_index, new_col_index))
        else:
            neighbours["left"] = (None, (row_index, new_col_index))

        return neighbours


    def check_dirty_of_neigbour(self, neighbour: tuple[str, tuple[int, int]]) -> bool:
        """ arg:
            (filed, (row_index, col_index)))
        return True if negihbour have in nearby "X" 
            in the future maybe and not "A" """
        
        (filed, (row_index, col_index)) = neighbour
        neighbours = self.calculate_neighbours(row_index= row_index, col_index=col_index)
        
        first_possible_moves = {} # "X"
        not_best_for_now_moves = {} # " "
        not_allowed_moves = {} #other robot
        for move, situation in neighbours.items():
            if situation[0] == "X":
                first_possible_moves[move] = situation
            elif situation[0] == " ":
                not_best_for_now_moves[move] = situation
            else:
                not_allowed_moves[move] = situation
        
        return len(first_possible_moves) > 0


    def policy(self, robot : str, policy_type : str = "greedy") -> str:
    #def policy(self, robot : str) -> str:
        """function of creating plan for next step of robot
            return move : str"""
        if robot not in self.list_of_robots:
            raise ValueError("There is no such robot to plan policy")
        
        actual_robot_row, actual_robot_col = self.position_of_robots[robot]

        if policy_type == "random":
            possible_random_moves = self.give_possible_moves_list(row_index=actual_robot_row, col_index=actual_robot_col)
            if possible_random_moves:
                return random.choice(possible_random_moves)
            return "stay"

        neighbours = self.calculate_neighbours(row_index=actual_robot_row, col_index=actual_robot_col)#dict of neighbours and what is in these fielads

        first_possible_moves = {} # "X"
        not_best_for_now_moves = {} # " "
        not_allowed_moves = {} #other robot
        for move, situation in neighbours.items():
            if situation[0] == "X":
                first_possible_moves[move] = situation
            elif situation[0] == " ":
                not_best_for_now_moves[move] = situation
            else:
                not_allowed_moves[move] = situation
        
        if len(first_possible_moves) == 0:
            #we need go deeper or check other fields and other dicts
            for move, situation in not_best_for_now_moves.items():
                if self.check_dirty_of_neigbour(neighbour=situation):
                    return move
        elif len(first_possible_moves) == 1:
            for move in first_possible_moves.keys():
                return move 
        else:
            for move, situation in first_possible_moves.items():
                if self.check_dirty_of_neigbour(neighbour=situation):
                    return move
        #if there was no first_possible_moves and no first possible_moves after not_best_moves
        for move in self.give_possible_moves_list(row_index=actual_robot_row, col_index=actual_robot_col):
            #in the future add another policy when there is no moves
            return move
        return "stay" #there is no need to action

        

         



# #stan1 = State()
# stan2 = State(defined_positions=defined_state_matrix, name="Room1")

# print(stan2)
# print(stan2.list_of_robots)
# print(stan2.position_of_robots)
# #stan2.calculate_reward()
# print("nagroda:", stan2.reward)

# # stan2.action("A0", "down")
# # print(stan2)
# # stan2.calculate_reward()
# # print("nagroda:", stan2.reward)

# # stan2.action("A0", "down")
# # print(stan2)
# # stan2.calculate_reward()
# # print("nagroda:", stan2.reward)

# #neighbours
# print(stan2.calculate_neighbours(1,1))

import time
import os

def clear_console():
    """Clears the console for better visualization."""
    os.system('cls' if os.name == 'nt' else 'clear')

def run_episode(max_steps: int = 50, target_reward: float = 1.0, policy_type: str = "greedy", init_type: str = "random", print_steps: bool = False, speed: float = 0.5) -> int:
    """
    Runs a single episode of robot operations.
    Returns the number of steps required to clean the room.
    """
    env = State(size_n=4, number_of_robots=2, init_type=init_type)
    
    steps = 0
    
    if print_steps:
        clear_console()
        print(f"--- INITIAL STATE ---")
        print(f"Policy: {policy_type} | Init: {init_type}")
        print(env)
        print(f"Initial Reward: {env.reward:.2f}")
        time.sleep(speed * 2)

    while env.reward < target_reward and steps < max_steps:
        steps += 1
        
        for robot in env.list_of_robots:
            chosen_move = env.policy(robot, policy_type=policy_type)
            
            if chosen_move != "stay":
                env.action(robot=robot, move=chosen_move)
                
        env.calculate_reward()
        
        if print_steps:
            clear_console()
            print(f"--- STEP {steps} ---")
            print(env)
            print(f"Current Reward: {env.reward:.2f}")
            time.sleep(speed)
            
    if print_steps:
        if env.reward >= target_reward:
            print(f"SUCCESS! Room cleaned in {steps} steps.")
        else:
            print(f"FAILED. Reached limit of {max_steps} steps.")
            
    return steps


def analyze_episodes(n_episodes: int = 10, max_steps: int = 100):
    """
    Run the episode multiple times and compute the average number of steps.
    """
    print(f"\n=== STARTING ANALYSIS FOR {n_episodes} EPISODES ===")

    test_cases = [
        {"policy": "greedy", "init": "random"},
        {"policy": "random", "init": "random"},       
        {"policy": "greedy", "init": "bottom_row"},   
        {"policy": "random", "init": "bottom_row"},
        {"policy": "greedy", "init": "not_bottom_row"},
    ]

    for test in test_cases:
        total_steps = 0
        success_count = 0

        for _ in range(n_episodes):
            steps = run_episode(
                max_steps=max_steps,
                target_reward=1.0,
                policy_type=test["policy"],
                init_type=test["init"],
                print_steps=False 
            )

            total_steps += steps
            if steps < max_steps:
                success_count += 1

        avg_steps = total_steps / n_episodes

        print(
            f"Policy: {test['policy']:<8} | "
            f"Start: {test['init']:<12} | "
            f"Avg. steps: {avg_steps:<5.1f} | "
            f"Successes: {success_count}/{n_episodes}"
        )


if __name__ == "__main__":
    print("Select mode:")
    print("1 - Visual Simulation (1 Episode)")
    print("2 - Statistical Analysis (50 Episodes)")
    
    choice = input("Enter 1 or 2: ")
    
    if choice == '1':
        # Wizualizacja pojedynczego przejścia z czyszczeniem konsoli (animacja)
        run_episode(max_steps=50, policy_type="greedy", init_type="random", print_steps=True, speed=0.4)
    elif choice == '2':
        # Cicha analiza statystyczna
        analyze_episodes(n_episodes=50, max_steps=100)
    else:
        print("Invalid choice.")