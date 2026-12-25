from random import choice, randint

import pygame


# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
DIRECTIONS = [UP, DOWN, LEFT, RIGHT]

# Пары направлений:
VERT = (UP, DOWN)
HORZ = (LEFT, RIGHT)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки и толщина:
BORDER_COLOR = (93, 216, 228)
BORDER_WIDTH = 1

# Цвет яблока:
APPLE_COLOR = (255, 0, 0)

# Цвет змейки:
SNAKE_COLOR = (0, 255, 0)

# Цвет камня:
STONE_COLOR = (128, 128, 128)

# Цвет мухомора:
MUSHROOM_COLOR = (200, 0, 0)

# Настройка точек мухамора:
MUSHROOM_COLOR_DOTS = (255, 255, 255)
MUSHROOM_DOTS_SIZE = 4

# Таймеры появления и исчезновения мухора:
MUSHROOM_TIMER_MIN = 100
MUSHROOM_TIMER_MAX = 400

# Настройки скорости:
SPEED = 10
SPEED_UP = 2
SPEED_UP_LEVEL = 5


def get_random_position() -> tuple[int, int]:
    """Получить случайную позицию на игровом поле."""
    return (int(randint(0, GRID_WIDTH - 1) * GRID_SIZE),
            int(randint(0, GRID_HEIGHT - 1) * GRID_SIZE))


class GameObject:
    """Базовый класс игровых объектов."""

    def __init__(self,
                 position: tuple[int, int] = (0, 0),
                 body_color: tuple[int, int, int] = (255, 255, 255)):
        self.position = position
        self.body_color = body_color

    def draw(self) -> None:
        """Отрисовать игровой объект."""
        pass


class Apple(GameObject):
    """Класс съедобного яблока."""

    def __init__(self):
        super().__init__((0, 0), APPLE_COLOR)
        self.randomize_position()

    def randomize_position(self) -> None:
        """Установить произвольную позицию."""
        self.position = get_random_position()

    def draw(self) -> None:
        """Отрисовать объект яблока."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, BORDER_WIDTH)


class Snake(GameObject):
    """Класс персонажа змейки."""

    def __init__(self):
        super().__init__((0, 0), SNAKE_COLOR)
        self.length = 1
        self.positions = [
            (GRID_WIDTH // 2 * GRID_SIZE, GRID_HEIGHT // 2 * GRID_SIZE)
        ]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None
        self.last_died = None

    def draw(self) -> None:
        """Отрисовать объект змейки."""
        for position in self.positions[:-1]:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

        head_rect = pygame.Rect(self.positions[0], (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, head_rect)
        pygame.draw.rect(screen, BORDER_COLOR, head_rect, 1)
        if self.last is not None:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)
        if self.last_died is not None:
            last_rect = pygame.Rect(self.last_died, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)
            self.last_died = None

    def move(self) -> None:
        """Выполнить перемещение змейки."""
        head = self.positions[0]
        x_pos = (head[0] + self.direction[0] * GRID_SIZE) % SCREEN_WIDTH
        y_pos = (head[1] + self.direction[1] * GRID_SIZE) % SCREEN_HEIGHT
        next_head = (
            SCREEN_WIDTH - x_pos if x_pos < 0 else x_pos,
            SCREEN_HEIGHT - y_pos if y_pos < 0 else y_pos
        )
        self.positions.insert(0, next_head)
        self.last = self.positions.pop()

    def reduce(self) -> None:
        """Уменьшить длину змейки на единицу."""
        self.length -= 1
        self.last_died = self.positions.pop()

    def reset(self) -> None:
        """Сбросить состояние змейки."""
        self.length = 1
        self.positions = [
            (GRID_WIDTH // 2 * GRID_SIZE, GRID_HEIGHT // 2 * GRID_SIZE)
        ]
        self.next_direction = None
        self.last = None

    def get_head_position(self) -> tuple[int, int]:
        """Получить позицию головы змейки."""
        return self.positions[0]

    def update_direction(self) -> None:
        """Обновить направление движения на основе нажатой клавиши."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None


class Stone(GameObject):
    """Класс каменного препятствия."""

    def __init__(self):
        super().__init__(get_random_position(), STONE_COLOR)

    def draw(self) -> None:
        """Отрисовать объект камня."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, BORDER_WIDTH)


class Mushroom(GameObject):
    """Класс несъедобного мухомора."""

    def __init__(self):
        super().__init__(get_random_position(), MUSHROOM_COLOR)
        self.dots_color = MUSHROOM_COLOR_DOTS
        self.dots_size = MUSHROOM_DOTS_SIZE
        self.dots_delta_pos = self.__get_dots()
        self.is_active = True

    def erase(self) -> None:
        """Стереть объект мухомора."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, rect)

    def draw(self) -> None:
        """Отрисовать объект мухомора."""
        if not self.is_active:
            return
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        x, y = self.position
        for dx, dy in self.dots_delta_pos:
            dot = pygame.Rect((x + dx, y + dy),
                              (self.dots_size, self.dots_size))
            pygame.draw.rect(screen, self.dots_color, dot)

    def __get_dots(self) -> list[tuple[int, int]]:
        """Получить позиции крапинок мухомора."""
        pos = (GRID_SIZE - self.dots_size) // 2
        dots = [
            (pos, pos),
            (0, 0),
            (0, GRID_SIZE - self.dots_size),
            (GRID_SIZE - self.dots_size, 0),
            (GRID_SIZE - self.dots_size, GRID_SIZE - self.dots_size)
        ]
        return dots


def handle_keys(snake: Snake) -> None:
    """Обработать нажатие клавиш."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and snake.direction not in VERT:
                snake.next_direction = UP
            if event.key == pygame.K_DOWN and snake.direction not in VERT:
                snake.next_direction = DOWN
            if event.key == pygame.K_LEFT and snake.direction not in HORZ:
                snake.next_direction = LEFT
            if event.key == pygame.K_RIGHT and snake.direction not in HORZ:
                snake.next_direction = RIGHT


def calculate_speed(level: int) -> int:
    """Расчитать скорость по текущему игровому уровню."""
    return SPEED + level * SPEED_UP


def check_collision_snake(snake: Snake) -> bool:
    """Проверить коллизии змейки."""
    return snake.length > 3 and snake.positions[0] in snake.positions[1:]


def check_collision_stone(snake: Snake, stone: Stone) -> bool:
    """Проверить коллизии змейки с камнем."""
    return stone.position == snake.positions[0]


def check_eating_apple(snake: Snake, apple: Apple) -> bool:
    """Проверить съедание яблока."""
    if apple.position != snake.positions[0]:
        return False
    snake.positions.append(snake.last)
    snake.last = None
    snake.length += 1
    apple.randomize_position()
    return True


def check_eating_mushroom(snake: Snake, mushroom: Mushroom) -> bool:
    """Проверить съедание мухомора."""
    if (not mushroom.is_active or snake.length == 1
            or mushroom.position != snake.positions[0]):
        return False
    snake.reduce()
    return True


def clear(screen: pygame.Surface) -> None:
    """Очистить экран."""
    screen.fill(BOARD_BACKGROUND_COLOR)


def check_position_and_shift(apple: Apple, stone: Stone) -> None:
    """Проверить позиции яблока и камня и сместить яблоко при совпадении."""
    if apple.position == stone.position:
        dx, dy = choice(DIRECTIONS)
        x, y = apple.position
        apple.position = (x + dx, y + dy)


pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
screen.fill(BOARD_BACKGROUND_COLOR)
pygame.display.set_caption('Змейка')
clock = pygame.time.Clock()


def main():
    """Запуск игры."""
    level = 0
    speed = calculate_speed(level)

    stone = Stone()
    stone.draw()
    mushroom = Mushroom()
    mushroom.draw()
    mushroom_timer = randint(MUSHROOM_TIMER_MIN, MUSHROOM_TIMER_MAX)
    snake = Snake()
    apple = Apple()
    check_position_and_shift(apple, stone)

    while True:
        clock.tick(speed)
        handle_keys(snake)
        snake.update_direction()
        snake.move()
        if check_collision_snake(snake) or check_collision_stone(snake, stone):
            clear(screen)
            snake.reset()
            level = 0
            speed = calculate_speed(level)
            stone.position = get_random_position()
            stone.draw()
            mushroom.is_active = True
            mushroom.position = get_random_position()
            mushroom_timer = randint(MUSHROOM_TIMER_MIN, MUSHROOM_TIMER_MAX)
            check_position_and_shift(apple, stone)
        if check_eating_mushroom(snake, mushroom):
            mushroom.erase()
            mushroom.is_active = False
            mushroom_timer = randint(MUSHROOM_TIMER_MIN, MUSHROOM_TIMER_MAX)
        if check_eating_apple(snake, apple):
            check_position_and_shift(apple, stone)
            if snake.length % SPEED_UP_LEVEL == 0:
                level += 1
                speed = calculate_speed(level)
        mushroom_timer -= 1
        if mushroom_timer <= 0:
            if mushroom.is_active:
                mushroom.erase()
            else:
                mushroom.position = get_random_position()
            mushroom_timer = randint(MUSHROOM_TIMER_MIN, MUSHROOM_TIMER_MAX)
            mushroom.is_active = not mushroom.is_active
        snake.draw()
        apple.draw()
        mushroom.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
