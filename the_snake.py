"""Игра «Змейка» на pygame."""
from random import randint

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Центр экрана — стартовая позиция змейки:
CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета:
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
BAD_APPLE_COLOR = (0, 0, 255)
STONE_COLOR = (128, 128, 128)

# Скорость движения змейки:
SPEED = 10

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Змейка')
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс игровых объектов."""

    def __init__(self, position=None, body_color=None):
        self.position = position
        self.body_color = body_color

    def randomize_position(self, occupied_positions=None):
        """Ставит объект в случайную свободную клетку поля."""
        occupied = occupied_positions or []
        while True:
            position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if position not in occupied:
                self.position = position
                return

    def draw(self):
        """Отрисовка объекта — переопределяется в наследниках."""
        pass


class Apple(GameObject):
    """Яблоко: увеличивает длину змейки."""

    def __init__(self, body_color=APPLE_COLOR, border_color=BORDER_COLOR):
        super().__init__(body_color=body_color)
        self.border_color = border_color
        self.randomize_position()

    def draw(self):
        """Рисует яблоко с рамкой."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, self.border_color, rect, 1)


class BadApple(GameObject):
    """«Неправильное» яблоко: уменьшает длину змейки."""

    def __init__(self, occupied_positions=None, body_color=BAD_APPLE_COLOR):
        super().__init__(body_color=body_color)
        self.randomize_position(occupied_positions)

    def draw(self):
        """Рисует «неправильное» яблоко с рамкой."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Stone(GameObject):
    """Камень: возвращает змейку в исходное состояние."""

    def __init__(self, occupied_positions=None, body_color=STONE_COLOR):
        super().__init__(body_color=body_color)
        self.randomize_position(occupied_positions)

    def draw(self):
        """Рисует камень с рамкой."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Змейка: хранится как список сегментов, голова — первый элемент."""

    def __init__(self, body_color=SNAKE_COLOR, border_color=BORDER_COLOR):
        super().__init__(body_color=body_color)
        self.border_color = border_color
        self.reset()

    def reset(self):
        """Возвращает змейку в исходное состояние."""
        self.positions = [CENTER]
        self.direction = RIGHT
        self.next_direction = None
        self.length = 1
        self.last = None

    def update_direction(self):
        """Обновляет направление движения после нажатия кнопки."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self, apple_position, bad_apple_position, stone_position):
        """Обновляет список сегментов за один шаг движения."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)

        if new_head == stone_position:
            self.reset()
            return
        if new_head == apple_position:
            self.length += 1
            self.last = None
        elif new_head == bad_apple_position:
            self.last = self.positions.pop()
            if self.length > 1:
                self.last = self.positions.pop()
                self.length -= 1
        else:
            self.last = self.positions.pop()

        if self.get_head_position() in self.positions[1:]:
            self.reset()

    def get_head_position(self):
        """Возвращает позицию головы змейки."""
        return self.positions[0]

    def draw(self):
        """Рисует все сегменты змейки и затирает клетку хвоста."""
        for position in self.positions:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, self.border_color, rect, 1)
        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)


def handle_keys(game_object):
    """Обрабатывает действия пользователя."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pygame.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pygame.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Создаёт игровые объекты и запускает игровой цикл."""
    pygame.init()
    snake = Snake()
    apple = Apple()
    bad_apple = BadApple(occupied_positions=[apple.position])
    stone = Stone(
        occupied_positions=[
            apple.position,
            bad_apple.position,
            snake.get_head_position(),
        ],
    )

    while True:
        clock.tick(SPEED)

        handle_keys(snake)
        snake.update_direction()
        snake.move(apple.position, bad_apple.position, stone.position)

        occupied = snake.positions + [stone.position]
        if snake.get_head_position() == apple.position:
            apple.randomize_position()
            bad_apple.randomize_position(occupied)
        elif snake.get_head_position() == bad_apple.position:
            bad_apple.randomize_position(occupied)

        screen.fill(BOARD_BACKGROUND_COLOR)
        apple.draw()
        bad_apple.draw()
        stone.draw()
        snake.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
