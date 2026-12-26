from logs import (
    logDebug,
    logInfo,
    logWarning,
    logError,
    logCritical,
    configure_logger,
)

DIFFUSION_COEF = 0.01
SIMU_TIME_STEP = 1


class ModelStableFuilds:
    def __init__(self, grid_width, grid_height):
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.table_velocity_x = [[]]
        self.table_velocity_y = [[]]
        self.table_velocity_temp_x = [[]]
        self.table_velocity_temp_y = [[]]
        self.table_value = [[]]  # TODO init
        self.table_value_type = [[]]  # TODO init

        self.init_table()

    def init_table(self):
        # init the table with default values
        for i in range(self.grid_width + 2):
            self.table.append([])
            for j in range(self.grid_height + 2):
                self.table_velocity_x = 0
                self.table_velocity_y = 0
                self.table_velocity_temp_x = 0
                self.table_velocity_temp_y = 0

    def set_boundary_conditions(self, computed_param, table):
        pass  # TODO apply limite condition to solve cells at boundary

    def linear_solver(self, computed_param, table, table_temp, coef_a, coef_c):
        #! im not using nb iteratin here cause I thought we do 1 it at a time, dunno if im right
        for i in range(1, self.grid_width + 2):
            for j in range(1, self.grid_height + 2):
                table[i][j] = (
                    table_temp[i][j]
                    + coef_a
                    * (
                        table[i - 1][j]
                        + table[i + 1][j]
                        + table[i][j - 1]
                        + table[i][j + 1]
                    )
                ) / coef_c
        self.set_boundary_conditions(computed_param, table)

    def swap_table(self, table_a, table_b):
        temp_table = table_a
        table_a = table_b
        table_b = temp_table

    def compute_diffusion_step(self):
        self.swap_table(self.table_velocity_x, self.table_velocity_temp_x)
        self.swap_table(self.table_velocity_y, self.table_velocity_temp_y)
        coef_a = (
            SIMU_TIME_STEP * DIFFUSION_COEF * self.grid_height * self.grid_width
        )
        # TODO create enum instead of using 1 or 2 for computed param
        self.linear_solver(
            1,
            self.table_velocity_x,
            self.table_velocity_temp_x,
            coef_a,
            coef_a * 4 + 1,
        )
        self.linear_solver(
            1,
            self.table_velocity_y,
            self.table_velocity_temp_y,
            coef_a,
            coef_a * 4 + 1,
        )


# TODO move function that do not need class outside of it (exmple swap table)
