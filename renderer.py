import tkinter as tk
from logs import (
    logDebug,
    logInfo,
    logWarning,
    logError,
    logCritical,
    configure_logger,
)

PIXEL_SIZE = 10

# x positive right
# y positive down
# 0,0 is up left


class Renderer(tk.Tk):
    def __init__(
        self,
        spellcast,
        grid_width,
        grid_height,
    ) -> None:
        super().__init__()
        self.spellcast = spellcast
        self.title("Spellcast")
        self.grid_width = grid_width
        self.grid_height = grid_height

        self.canvas = tk.Canvas(
            self,
            width=grid_width * PIXEL_SIZE,
            height=grid_height * PIXEL_SIZE,
            bg="black",
            highlightthickness=0,
        )
        self.canvas.pack()

        self.pixels = [[]]
        self.random_shit_test = "red"

    def render_loop(self):
        """
        Function called each time the tk mainloop loops.
        """
        logDebug("Update loop")
        table = self.spellcast.model.compute_main_simu_step()
        for j in range(len(table)):
            for i in range(len(table[j])):
                color = self.scalar_to_color(table[i][j])
                color_hex = "#{:02x}{:02x}{:02x}".format(*color)
                self.update_pixel(j, i, color_hex)
        # self.update_pixel(4, 6, self.random_shit_test)
        # self.update_pixel(7, 6, self.random_shit_test)
        # self.random_shit_test = (
        #    "red" if self.random_shit_test != "red" else "green"
        # )
        # logDebug(self.random_shit_test)
        self.after(30, self.render_loop)

    def init_drawing(self):
        self.pixels = []

        for j in range(self.grid_height):
            row = []

            for i in range(self.grid_width):
                pixel = self.draw_pixel(i, j, "black")
                row.append(pixel)

            self.pixels.append(row)

    def draw_pixel(self, x, y, color):
        return self.canvas.create_rectangle(
            x * PIXEL_SIZE,
            y * PIXEL_SIZE,
            (x + 1) * PIXEL_SIZE,
            (y + 1) * PIXEL_SIZE,
            fill=color,
            outline=color,
        )

    def update_pixel(self, x, y, color):
        self.canvas.itemconfig(self.pixels[y][x], fill=color)

    def test_renderer(self):
        self.init_drawing()
        self.update_pixel(2, 1, "gray")
        self.update_pixel(3, 1, "gray")
        self.update_pixel(8, 1, "gray")
        self.update_pixel(9, 1, "gray")

        self.update_pixel(2, 2, "gray")
        self.update_pixel(3, 2, "gray")
        self.update_pixel(4, 2, "gray")
        self.update_pixel(7, 2, "gray")
        self.update_pixel(8, 2, "gray")
        self.update_pixel(9, 2, "gray")

        self.update_pixel(3, 3, "gray")
        self.update_pixel(4, 3, "gray")
        self.update_pixel(5, 3, "gray")
        self.update_pixel(6, 3, "gray")
        self.update_pixel(7, 3, "gray")
        self.update_pixel(8, 3, "gray")

        self.update_pixel(3, 4, "gray")
        self.update_pixel(4, 4, "gray")
        self.update_pixel(5, 4, "gray")
        self.update_pixel(6, 4, "gray")
        self.update_pixel(7, 4, "gray")
        self.update_pixel(8, 4, "gray")

        self.update_pixel(2, 5, "gray")
        self.update_pixel(3, 5, "gray")
        self.update_pixel(4, 5, "gray")
        self.update_pixel(5, 5, "white")
        self.update_pixel(6, 5, "white")
        self.update_pixel(7, 5, "gray")
        self.update_pixel(8, 5, "gray")
        self.update_pixel(9, 5, "gray")

        self.update_pixel(2, 6, "gray")
        self.update_pixel(3, 6, "white")
        self.update_pixel(4, 6, "green")
        self.update_pixel(5, 6, "white")
        self.update_pixel(6, 6, "white")
        self.update_pixel(7, 6, "green")
        self.update_pixel(8, 6, "white")
        self.update_pixel(9, 6, "gray")

        self.update_pixel(2, 7, "gray")
        self.update_pixel(3, 7, "white")
        self.update_pixel(4, 7, "white")
        self.update_pixel(5, 7, "pink")
        self.update_pixel(6, 7, "pink")
        self.update_pixel(7, 7, "white")
        self.update_pixel(8, 7, "white")
        self.update_pixel(9, 7, "gray")

        self.update_pixel(3, 8, "gray")
        self.update_pixel(4, 8, "white")
        self.update_pixel(5, 8, "white")
        self.update_pixel(6, 8, "white")
        self.update_pixel(7, 8, "white")
        self.update_pixel(8, 8, "gray")

        self.update_pixel(4, 9, "gray")
        self.update_pixel(5, 9, "gray")
        self.update_pixel(6, 9, "gray")
        self.update_pixel(7, 9, "gray")

        self.after(1000, self.render_loop)
        self.mainloop()

    def scalar_to_color(self, value):
        value = max(0.0, min(value, 1.0))

        red = int(value * 255)
        green = 0
        blue = int((1.0 - value) * 255)

        return (red, green, blue)
