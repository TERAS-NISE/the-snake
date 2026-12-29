"""Игра «Изгиб Питона»: классическая «Змейка» на Pygame."""

from random import choice

import pygame

# Размеры поля и сетки.
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Направления движения.
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета.
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки (кадров в секунду).
SPEED = 10

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Изгиб Питона')
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс игрового объекта."""

    def __init__(self, body_color=None):
        """Задать позицию в центре экрана и цвет объекта."""
        self.position = CENTER
        self.body_color = body_color

    def draw(self):
        """Отрисовать объект. Переопределяется в дочерних классах."""
        pass

    def draw_cell(self, position):
        """Закрасить одну ячейку цветом объекта и обвести её."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Яблоко, появляющееся в случайной ячейке поля."""

    def __init__(self, occupied=None):
        """Задать цвет яблока и случайную начальную позицию."""
        super().__init__(APPLE_COLOR)
        self.randomize_position(occupied)

    def randomize_position(self, occupied=None):
        """Переместить яблоко в случайную свободную ячейку."""
        occupied = set(occupied or [])
        free_cells = [
            (x * GRID_SIZE, y * GRID_SIZE)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x * GRID_SIZE, y * GRID_SIZE) not in occupied
        ]
        if free_cells:
            self.position = choice(free_cells)

    def draw(self):
        """Отрисовать яблоко."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Змейка: список сегментов и правила их движения."""

    def __init__(self):
        """Создать змейку из одной головы, движущуюся вправо."""
        super().__init__(SNAKE_COLOR)
        self.reset()

    def update_direction(self):
        """Применить направление, выбранное игроком."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Сдвинуть змейку на одну ячейку, проходя сквозь стены."""
        head_x, head_y = self.get_head_position()
        step_x, step_y = self.direction
        new_head = (
            (head_x + step_x * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + step_y * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)
        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def draw(self):
        """Затереть след и отрисовать все сегменты змейки."""
        if self.last:
            rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, rect)
        for position in self.positions:
            self.draw_cell(position)

    def get_head_position(self):
        """Вернуть координаты головы."""
        return self.positions[0]

    def reset(self):
        """Вернуть змейку в начальное состояние."""
        self.length = 1
        self.positions = [CENTER]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None


def handle_keys(game_object):
    """Обработать закрытие окна и нажатия стрелок."""
    controls = {
        pygame.K_UP: (UP, DOWN),
        pygame.K_DOWN: (DOWN, UP),
        pygame.K_LEFT: (LEFT, RIGHT),
        pygame.K_RIGHT: (RIGHT, LEFT),
    }
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN and event.key in controls:
            new_direction, opposite = controls[event.key]
            if game_object.direction != opposite:
                game_object.next_direction = new_direction


def main():
    """Запустить основной игровой цикл."""
    pygame.display.init()
    screen.fill(BOARD_BACKGROUND_COLOR)
    snake = Snake()
    apple = Apple(snake.positions)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)
        elif snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)
            screen.fill(BOARD_BACKGROUND_COLOR)

        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
