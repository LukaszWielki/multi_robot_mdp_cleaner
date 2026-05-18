#dirty filed = "X"
#clean field = " "
#robot = "A0", "A1", ...

defined_state = {(0,0): "X", (0,1): "X", (0,2): "X", (0,3): "X",
                 (1,0): "A0", (1,1): " ", (1,2): " ", (1,3): "X",
                 (2,0): "X", (2,1): " ", (2,2): " ", (2,3): "X",
                 (3,0): "X", (3,1): "X", (3,2): "X", (3,3): "A1"}
defined_state_matrix = [["X", "X", "X", "X"],
                        ["A0", " ", " ", "X"],
                        ["X", " ", " ", "X"],
                        ["X", "X", "X", "A1"]]

class State:
    def __init__(self, name: str = "Room0", defined_positions: dict = None, size_n: int = 4, number_of_robots: int = 2):
        """Class representing state of the envioremnt.
        Args:
            name (str, optional): Name of the state. Defaults to "Room0".
            defined_positions (dict, optional): Dictionary of defined positions in the environment. Defaults to None.
            size_n (int, optional): Size of the environment. Defaults to 4.
            number_of_robots (int, optional): Number of robots in the environment. Defaults to 2.
       """
        self.name = name
        if defined_positions is not None:
            if isinstance(defined_positions, dict):
                self.defined_positions = defined_positions
            else:
                raise ValueError("arg of class State:defined_positions should be a dictionary")
        else:
            self.defined_positions = [[None * size_n] * size_n]      

for key, value in defined_state.items():

    print(f"Position: {key}, Value: {value}")

for row in defined_state_matrix:
    if "X" in row:
        print("Row contains 'X'")

if "X" in defined_state.values():
    print("Dictionary contains 'X'")