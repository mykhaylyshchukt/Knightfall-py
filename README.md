# 2D Platformer Game

![game](https://github.com/user-attachments/assets/e8cebadb-1f9e-4f02-913f-604454613de4)

A 2D platformer game built with Python and the `SimpleGUICS2Pygame` library. The player navigates through various levels, jumping on platforms, avoiding enemies, and collecting items.

## Features

*   Multiple levels and scenes with unique designs.
*   Player character with idle, walk, jump, and attack animations.
*   Patrolling enemies.
*   Collision detection.
*   Health system.

## Setup and Installation

1.  **Clone the repository:**
    ```sh
    git clone <your-repository-url>
    cd <repository-folder>
    ```

2.  **Install dependencies:**
    Create a `requirements.txt` file and then run:
    ```sh
    pip install -r requirements.txt
    ```

3.  **Run the game:**
    ```sh
    python main.py
    ```

## How to Play

*   **Left Arrow:** Move left
*   **Right Arrow:** Move right
*   **Spacebar:** Jump
*   **X Key:** Attack
*   **C Key:** Toggle collision hitboxes
![hitbox](https://github.com/user-attachments/assets/d5913909-589c-41d0-abda-77a7d4e487c8)


## Project Structure
```
.
├── main.py           # Main game loop and logic
├── level_design.py   # Script for designing and testing levels
├── tile.py           # Tile class definition (currently needs refactoring)
├── requirements.txt  # Project dependencies
├── LICENSE           # MIT License
└── README.md         # This file

```

