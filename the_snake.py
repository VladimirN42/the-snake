"""Игра «Змейка» на pygame."""
import random
from random import randint

import pygame as pg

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

# Скорость движения змейки (кадров в секунду):
SPEED = 10

# Инициализация Pygame до создания окна:
pg.init()

# Настройка игрового окна:
screen = pg.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32,
)
pg.display.set_caption('Змейка')
clock = pg.time.Clock()


class GameObject:
    """Базовый класс игровых объектов."""

    def __init__(self, position=None, body_color=None):
        """Инициализирует объект с позицией и цветом.

        :param position: начальная позиция объекта (x, y) в пикселях.
        :param body_color: цвет объекта в формате RGB.
        """
        self.position = position
        self.body_color = body_color

    def randomize_position(self, occupied_positions):
        """Ставит объект в случайную свободную клетку поля.

        :param occupied_positions: занятые клетки поля
            (кортежи координат). Передача обязательна: без неё объект
            может оказаться на уже занятой клетке.
        """
        while True:
            position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if position not in occupied_positions:
                self.position = position
                return

    def _draw_cell(self, position=None, color=None):
        """Отрисовывает одну клетку объекта с рамкой.

        Защищённый метод: используется только самим объектом
        и наследниками.

        :param position: позиция клетки (x, y) в пикселях;
            по умолчанию — собственная позиция объекта.
        :param color: цвет заливки клетки;
            по умолчанию — собственный цвет объекта.
        """
        if position is None:
            position = self.position
        if color is None:
            color = self.body_color

        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, color, rect)
        pg.draw.rect(screen, BORDER_COLOR, rect, 1)

    def draw(self):
        """Отрисовывает объект — переопределяется в наследниках.

        :raises NotImplementedError: если наследник не переопределил
            метод.
        """
        raise NotImplementedError(
            'Метод draw должен быть реализован в наследнике',
        )


class Apple(GameObject):
    """Яблоко: при поедании увеличивает длину змейки."""

    def __init__(self, occupied_positions=None,
                 body_color=APPLE_COLOR,
                 border_color=BORDER_COLOR):
        """Инициализирует яблоко и ставит его на свободную клетку.

        :param occupied_positions: занятые клетки поля;
            если не переданы, яблоко ставится на любую клетку.
        :param body_color: цвет яблока в формате RGB.
        :param border_color: цвет рамки яблока в формате RGB.
        """
        super().__init__(body_color=body_color)
        self.border_color = border_color
        self.randomize_position(occupied_positions or [])

    def draw(self):
        """Рисует яблоко с рамкой."""
        self._draw_cell()


class BadApple(GameObject):
    """«Неправильное» яблоко: при поедании уменьшает длину змейки."""

    def __init__(self, occupied_positions, body_color=BAD_APPLE_COLOR):
        """Инициализирует «неправильное» яблоко на свободной клетке.

        :param occupied_positions: занятые клетки поля.
        :param body_color: цвет яблока в формате RGB.
        """
        super().__init__(body_color=body_color)
        self.randomize_position(occupied_positions)

    def draw(self):
        """Рисует «неправильное» яблоко с рамкой."""
        self._draw_cell()


class Stone(GameObject):
    """Камень: при столкновении возвращает змейку в исходное состояние."""

    def __init__(self, occupied_positions, body_color=STONE_COLOR):
        """Инициализирует камень на свободной клетке.

        :param occupied_positions: занятые клетки поля.
        :param body_color: цвет камня в формате RGB.
        """
        super().__init__(body_color=body_color)
        self.randomize_position(occupied_positions)

    def draw(self):
        """Рисует камень с рамкой."""
        self._draw_cell()


class Snake(GameObject):
    """Змейка: хранится как список сегментов, голова — первый элемент."""

    def __init__(self, body_color=SNAKE_COLOR, border_color=BORDER_COLOR):
        """Инициализирует змейку с цветом и рамкой.

        :param body_color: цвет тела змейки в формате RGB.
        :param border_color: цвет рамки сегментов в формате RGB.
        """
        super().__init__(body_color=body_color)
        self.border_color = border_color
        self.reset()

    def reset(self):
        """Возвращает змейку в исходное состояние.

        Позиция — центр поля, направление выбирается случайным
        образом, чтобы каждая новая игра начиналась по-разному.
        """
        self.positions = [CENTER]
        self.direction = random.choice((UP, DOWN, LEFT, RIGHT))
        self.next_direction = None
        self.length = 1
        self.last = None

    def update_direction(self, new_direction):
        """Запоминает новое направление, если оно допустимо.

        Разворот на 180 градусов запрещён.

        :param new_direction: новое направление движения (кортеж).
        """
        opposite = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}
        if new_direction != opposite.get(self.direction):
            self.next_direction = new_direction

    def move(self):
        """Обновляет список сегментов за один шаг движения.

        Метод отвечает только за перемещение: проверки столкновений
        и реакции на другие объекты выполняются вне класса.
        Хвост удаляется, только если длина не увеличилась.
        """
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)

        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def get_head_position(self):
        """Возвращает позицию головы змейки.

        :return: позиция головы (x, y) в пикселях.
        """
        return self.positions[0]

    def self_collided(self):
        """Проверяет, столкнулась ли змейка сама с собой.

        :return: True, если голова пересекается с телом, иначе False.
        """
        head = self.get_head_position()
        return head in self.positions[1:]

    def draw(self):
        """Рисует голову змейки и затирает клетку прежнего хвоста."""
        self._draw_cell(self.get_head_position())
        if self.last is not None:
            last_rect = pg.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pg.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)


def handle_keys(game_object):
    """Обрабатывает действия пользователя.

    Закрытие окна завершает игру, нажатие стрелок меняет
    направление движения змейки.

    :param game_object: змейка, в которой обновляется направление.
    """
    direction_map = {
        pg.K_UP: UP,
        pg.K_DOWN: DOWN,
        pg.K_LEFT: LEFT,
        pg.K_RIGHT: RIGHT,
    }
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit('Игра завершена пользователем')

        if event.type == pg.KEYDOWN:
            new_dir = direction_map.get(event.key)
            if new_dir is not None:
                game_object.update_direction(new_dir)


def erase_cell(position):
    """Закрашивает клетку цветом фона.

    Нужна перед перемещением объекта: без затирания прежней клетки
    на поле остаётся «призрак» объекта.

    :param position: позиция клетки (x, y) в пикселях.
    """
    rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
    pg.draw.rect(screen, BOARD_BACKGROUND_COLOR, rect)


def reset_game_objects(snake, apple, bad_apple, stone):
    """Размещает объекты заново и перерисовывает всё поле.

    Вызывается после сброса змейки, чтобы объекты не оказались
    на клетках змейки и не пересекались между собой.

    :param snake: змейка.
    :param apple: обычное яблоко.
    :param bad_apple: «неправильное» яблоко.
    :param stone: камень.
    """
    apple.randomize_position(snake.positions)
    bad_apple.randomize_position(snake.positions + [apple.position])
    stone.randomize_position(
        snake.positions + [apple.position, bad_apple.position],
    )
    screen.fill(BOARD_BACKGROUND_COLOR)
    apple.draw()
    bad_apple.draw()
    stone.draw()
    snake.draw()
    pg.display.update()


def main():
    """Создаёт игровые объекты и запускает игровой цикл."""
    snake = Snake()

    apple = Apple(occupied_positions=snake.positions)
    bad_apple = BadApple(snake.positions + [apple.position])
    stone = Stone(
        snake.positions + [apple.position, bad_apple.position],
    )

    # Начальная отрисовка: заливаем фон один раз до цикла
    screen.fill(BOARD_BACKGROUND_COLOR)
    apple.draw()
    bad_apple.draw()
    stone.draw()
    snake.draw()
    pg.display.update()

    while True:
        clock.tick(SPEED)

        handle_keys(snake)
        snake.move()

        head = snake.get_head_position()

        # Столкновение с камнем: сброс игры
        if head == stone.position:
            snake.reset()
            reset_game_objects(snake, apple, bad_apple, stone)
            continue

        # Столкновение с собой: сброс игры
        if snake.self_collided():
            snake.reset()
            reset_game_objects(snake, apple, bad_apple, stone)
            continue

        # Поедание яблока: рост змейки и перемещение объектов
        if head == apple.position:
            snake.length += 1
            # move() уже отрезал хвост — возвращаем сегмент на место,
            # чтобы змейка реально выросла, и не стираем его клетку
            snake.positions.append(snake.last)
            snake.last = None
            # Затираем старые места перед перемещением объектов
            erase_cell(apple.position)
            erase_cell(bad_apple.position)
            apple.randomize_position(snake.positions + [stone.position])
            bad_apple.randomize_position(
                snake.positions + [apple.position, stone.position],
            )

        # Поедание плохого яблока: укорачивание змейки
        elif head == bad_apple.position:
            if snake.length > 1:
                snake.length -= 1
                # Клетку хвоста, отрезанного в move(), нужно стереть
                # отдельно, иначе она останется на поле
                erase_cell(snake.last)
                # Отрезаем ещё один сегмент:
                # его клетку сотрёт snake.draw()
                snake.last = snake.positions.pop()
            # Затираем старое место плохого яблока перед перемещением
            erase_cell(bad_apple.position)
            bad_apple.randomize_position(
                snake.positions + [apple.position, stone.position],
            )

        # Отрисовка кадра: рисуем только изменения,
        # фон не заливаем каждый такт
        apple.draw()
        bad_apple.draw()
        stone.draw()
        snake.draw()
        pg.display.update()


if __name__ == '__main__':
    main()
