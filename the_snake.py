"""Игра «Изгиб Питона» — классическая «Змейка» на Pygame в стиле ООП.

Правила:
* змейка состоит из сегментов и постоянно движется в одном из четырёх
  направлений, назад развернуться нельзя;
* съеденное яблоко увеличивает длину змейки на один сегмент;
* через границы поля змейка проходит «насквозь» и появляется с другой
  стороны;
* столкновение с собственным телом начинает игру заново.
"""

from random import randint

import pygame

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

BOARD_BACKGROUND_COLOR = (0, 0, 0)

BORDER_COLOR = (93, 216, 228)

APPLE_COLOR = (255, 0, 0)

SNAKE_COLOR = (0, 255, 0)

SPEED = 20

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Изгиб Питона')

clock = pygame.time.Clock()


class GameObject:
    """Базовый класс игровых объектов на поле.

    Хранит общие для всех объектов атрибуты: позицию на игровом поле
    и цвет. Конкретный способ отрисовки задаётся в дочерних классах.
    """

    def __init__(self, position=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2),
                 body_color=None):
        """Инициализирует игровой объект.

        Args:
            position: Кортеж с координатами верхнего левого угла объекта.
                По умолчанию — центр игрового поля.
            body_color: Цвет объекта в формате RGB. По умолчанию не задан
                и определяется в дочерних классах.
        """
        self.position = position
        self.body_color = body_color

    def draw(self):
        """Отрисовывает объект на игровом поле.

        Абстрактный метод: в базовом классе ничего не делает и должен
        быть переопределён в наследниках.
        """
        pass


class Apple(GameObject):
    """Яблоко — еда для змейки, появляющаяся в случайной клетке поля."""

    def __init__(self):
        """Создаёт яблоко красного цвета в случайной клетке поля."""
        super().__init__(body_color=APPLE_COLOR)
        self.randomize_position()

    def randomize_position(self):
        """Задаёт яблоку новые случайные координаты в пределах поля.

        Координаты кратны размеру клетки, поэтому яблоко всегда
        попадает точно в клетку игрового поля.
        """
        self.position = (
            randint(0, GRID_WIDTH - 1) * GRID_SIZE,
            randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
        )

    def draw(self):
        """Отрисовывает яблоко на игровой поверхности."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Змейка: список координат сегментов и логика её поведения.

    Первый элемент списка `positions` — голова змейки, последний —
    кончик хвоста.
    """

    def __init__(self):
        """Создаёт змейку длиной один сегмент в центре игрового поля."""
        super().__init__(body_color=SNAKE_COLOR)
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def update_direction(self):
        """Применяет направление, выбранное игроком.

        Разворот на 180 градусов запрещён: такое направление
        игнорируется. После применения `next_direction` сбрасывается.
        """
        if self.next_direction:
            opposite = (-self.direction[0], -self.direction[1])
            if self.next_direction != opposite:
                self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Перемещает змейку на одну клетку в текущем направлении.

        В начало списка `positions` добавляется новая голова, а хвост
        удаляется, только если змейка не выросла. Удалённый хвост
        сохраняется в атрибут `last`, чтобы затереть его при отрисовке.
        Выход за границу поля переносит голову на противоположную сторону.
        """
        head_x, head_y = self.get_head_position()
        direction_x, direction_y = self.direction
        new_head = (
            (head_x + direction_x * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + direction_y * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)
        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def draw(self):
        """Отрисовывает змейку и затирает след от удалённого хвоста."""
        for position in self.positions[:-1]:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

        head_rect = pygame.Rect(self.get_head_position(),
                                (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, head_rect)
        pygame.draw.rect(screen, BORDER_COLOR, head_rect, 1)

        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

    def get_head_position(self):
        """Возвращает координаты головы змейки — первого сегмента.

        Returns:
            Кортеж с координатами головы змейки.
        """
        return self.positions[0]

    def reset(self):
        """Возвращает змейку и игровое поле в начальное состояние."""
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None
        screen.fill(BOARD_BACKGROUND_COLOR)


def handle_keys(game_object):
    """Обрабатывает события клавиатуры и задаёт направление змейки.

    Args:
        game_object: Объект змейки, у которого меняется атрибут
            `next_direction`.
    """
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
    """Запускает основной цикл игры «Изгиб Питона»."""
    snake = Snake()
    apple = Apple()
    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position()

            while (apple.position in snake.positions
                   and snake.length < GRID_WIDTH * GRID_HEIGHT):
                apple.randomize_position()

        if snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            apple.randomize_position()

        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
