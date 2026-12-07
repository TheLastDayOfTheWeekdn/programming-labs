import math
import random
import tkinter as tk
from tkinter import ttk, messagebox


# КЛАССЫ МОДЕЛИ (не импортируют tkinter)


class Obstacle:
    """Модель препятствия (круг) на плоскости."""

    def __init__(self, x: float, y: float, radius: float):
        self.x = float(x)
        self.y = float(y)
        self.radius = radius  # Используется property для проверки

    @property
    def radius(self) -> float:
        return self._radius

    @radius.setter
    def radius(self, value: float):
        if value <= 0:
            raise ValueError("Радиус препятствия должен быть больше 0")
        self._radius = float(value)

    def __str__(self) -> str:
        return f"Obstacle(x={self.x:.1f}, y={self.y:.1f}, r={self.radius:.1f})"


class Lidar:
    """Базовая модель лидара."""

    def __init__(self, x: float, y: float, num_beams: int, max_range: float):
        self.x = float(x)
        self.y = float(y)
        self.num_beams = num_beams  # Используется property для проверки
        self.max_range = float(max_range)

    @property
    def num_beams(self) -> int:
        return self._num_beams

    @num_beams.setter
    def num_beams(self, value: int):
        if not isinstance(value, int) or value <= 0:
            raise ValueError("Число лучей должно быть целым положительным числом")
        self._num_beams = value

    def scan(self, obstacles: list) -> list:
        """Возвращает список расстояний до ближайшего препятствия для каждого луча."""
        distances = []
        for i in range(self.num_beams):
            angle = 2 * math.pi * i / self.num_beams
            dx = math.cos(angle)
            dy = math.sin(angle)
            min_dist = self.max_range

            for obs in obstacles:
                dist = self._ray_circle_intersection(self.x, self.y, dx, dy, obs.x, obs.y, obs.radius)
                if dist is not None and dist < min_dist:
                    min_dist = dist

            distances.append(min_dist)
        return distances

    def _ray_circle_intersection(self, ox, oy, dx, dy, cx, cy, r) -> float:
        """Вычисляет расстояние от точки (ox, oy) по направлению (dx, dy) до окружности."""
        ocx = ox - cx
        ocy = oy - cy
        b = 2 * (dx * ocx + dy * ocy)
        c = ocx ** 2 + ocy ** 2 - r ** 2
        discriminant = b ** 2 - 4 * c

        if discriminant < 0:
            return None  # Нет пересечения

        t1 = (-b - math.sqrt(discriminant)) / 2
        t2 = (-b + math.sqrt(discriminant)) / 2

        # Нас интересует ближайшее положительное пересечение
        valid_t = [t for t in (t1, t2) if t > 0]
        if not valid_t:
            return None

        t = min(valid_t)
        return t if t <= self.max_range else None

    def __str__(self) -> str:
        return f"Lidar(x={self.x}, y={self.y}, beams={self.num_beams}, range={self.max_range})"


class NoisyLidar(Lidar):
    """Модель лидара с шумом измерений (наследник Lidar)."""

    def __init__(self, x: float, y: float, num_beams: int, max_range: float, noise_level: float = 0.05):
        super().__init__(x, y, num_beams, max_range)
        self.noise_level = noise_level

    def scan(self, obstacles: list) -> list:
        """Переопределённый метод: добавляет случайный шум к измерениям (полиморфизм)."""
        clean_distances = super().scan(obstacles)
        noisy_distances = []
        for d in clean_distances:
            if d < self.max_range:
                # Шум пропорционален расстоянию
                noise = random.uniform(-d * self.noise_level, d * self.noise_level)
                noisy_d = max(0.0, d + noise)
                noisy_distances.append(noisy_d)
            else:
                noisy_distances.append(d)
        return noisy_distances

    def __str__(self) -> str:
        return f"NoisyLidar(x={self.x}, y={self.y}, beams={self.num_beams}, range={self.max_range}, noise={self.noise_level})"


# КЛАСС ИНТЕРФЕЙСА

class LidarApp(tk.Tk):
    """Главное окно приложения."""

    def __init__(self):
        super().__init__()
        self.title("Вариант 14: Лидар на плоскости")
        self.geometry("620x520")
        self.resizable(False, False)

        self.obstacles = []
        self.lidar_type = tk.StringVar(value="NoisyLidar")
        # Инициализация модели
        self.lidar = NoisyLidar(300, 250, 36, 200.0, noise_level=0.1)

        self._build_widgets()
        self._redraw()

    def _build_widgets(self):
        # 1. Canvas для отрисовки (виджет 1)
        self.canvas = tk.Canvas(self, width=400, height=400, bg="white")
        self.canvas.grid(row=0, column=0, rowspan=4, padx=10, pady=10)
        self.canvas.bind("<Button-1>", self._add_obstacle)

        # Панель управления
        panel = ttk.LabelFrame(self, text="Управление")  # Виджет 2 (рамка)
        panel.grid(row=0, column=1, sticky="n", padx=10, pady=10)

        # 2. Combobox для выбора типа лидара (виджет 3)
        ttk.Label(panel, text="Тип лидара:").pack(anchor="w", pady=(5, 2))
        self.type_combo = ttk.Combobox(panel, textvariable=self.lidar_type,
                                       values=["Lidar", "NoisyLidar"], state="readonly")
        self.type_combo.pack(fill="x", pady=2)
        self.type_combo.bind("<<ComboboxSelected>>", self._on_type_change)

        # 3. Entry для ввода числа лучей (виджет 4)
        ttk.Label(panel, text="Число лучей:").pack(anchor="w", pady=(10, 2))
        self.beams_var = tk.IntVar(value=36)
        self.beams_entry = ttk.Entry(panel, textvariable=self.beams_var)
        self.beams_entry.pack(fill="x", pady=2)
        ttk.Button(panel, text="Применить", command=self._update_lidar_params).pack(fill="x", pady=2)  # Виджет 5

        # 4. Label для вывода минимального расстояния (виджет 6)
        ttk.Label(panel, text="Мин. расстояние:").pack(anchor="w", pady=(10, 2))
        self.min_dist_var = tk.StringVar(value="Нет препятствий")
        ttk.Label(panel, textvariable=self.min_dist_var, foreground="blue", font=("Arial", 10, "bold")).pack(fill="x",
                                                                                                             pady=2)

        # 5. Кнопка очистки
        ttk.Button(panel, text="Очистить препятствия", command=self._clear_obstacles).pack(fill="x", pady=15)

        # Информационная надпись внизу
        self.info_label = ttk.Label(self, text="ЛКМ по полю: добавить препятствие")
        self.info_label.grid(row=4, column=0, columnspan=2, pady=5)

    def _on_type_change(self, event=None):
        """Обработчик смены типа лидара (демонстрация полиморфизма)."""
        try:
            beams = int(self.beams_var.get())
            if self.lidar_type.get() == "Lidar":
                self.lidar = Lidar(self.lidar.x, self.lidar.y, beams, self.lidar.max_range)
            else:
                self.lidar = NoisyLidar(self.lidar.x, self.lidar.y, beams, self.lidar.max_range, noise_level=0.1)
            self._redraw()
        except ValueError as e:
            messagebox.showerror("Ошибка ввода", "Число лучей должно быть целым числом.")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def _update_lidar_params(self):
        """Обновление параметров лидара с обработкой некорректного ввода."""
        try:
            beams = int(self.beams_var.get())
            if self.lidar_type.get() == "Lidar":
                self.lidar = Lidar(self.lidar.x, self.lidar.y, beams, self.lidar.max_range)
            else:
                self.lidar = NoisyLidar(self.lidar.x, self.lidar.y, beams, self.lidar.max_range, noise_level=0.1)
            self._redraw()
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Число лучей должно быть целым числом.")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def _add_obstacle(self, event):
        """Добавление препятствия по клику мыши."""
        try:
            r = 20.0  # Радиус по умолчанию
            obs = Obstacle(event.x, event.y, r)
            self.obstacles.append(obs)
            self._redraw()
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))

    def _clear_obstacles(self):
        """Очистка списка препятствий."""
        self.obstacles.clear()
        self._redraw()

    def _redraw(self):
        """Перерисовка холста и обновление индикаторов."""
        self.canvas.delete("all")

        # Сетка координат
        self.canvas.create_line(0, 250, 400, 250, fill="#ccc")
        self.canvas.create_line(300, 0, 300, 400, fill="#ccc")

        # Отрисовка лидара (красная точка)
        lx, ly = self.lidar.x, self.lidar.y
        self.canvas.create_oval(lx - 5, ly - 5, lx + 5, ly + 5, fill="red")

        # Сканирование и отрисовка лучей
        distances = self.lidar.scan(self.obstacles)
        min_dist = self.lidar.max_range

        for i, dist in enumerate(distances):
            angle = 2 * math.pi * i / self.lidar.num_beams
            dx = math.cos(angle)
            dy = math.sin(angle)

            end_x = lx + dist * dx
            end_y = ly + dist * dy

            # Цвет луча: зелёный, если есть препятствие, иначе серый
            color = "green" if dist < self.lidar.max_range else "gray"
            self.canvas.create_line(lx, ly, end_x, end_y, fill=color, width=1)

            if dist < min_dist:
                min_dist = dist

        # Отрисовка препятствий (синие круги)
        for obs in self.obstacles:
            self.canvas.create_oval(obs.x - obs.radius, obs.y - obs.radius,
                                    obs.x + obs.radius, obs.y + obs.radius,
                                    fill="lightblue", outline="black")

        # Обновление текстового индикатора
        if min_dist < self.lidar.max_range:
            self.min_dist_var.set(f"{min_dist:.1f} пикс.")
        else:
            self.min_dist_var.set("Нет препятствий")


def main():
    """Точка входа в приложение."""
    app = LidarApp()
    app.mainloop()


if __name__ == "__main__":
    main()
