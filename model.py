from logs import (
    logDebug,
    logInfo,
    logWarning,
    logError,
    logCritical,
    configure_logger,
)
import math

DIFFUSION_COEF = 0.001
SIMU_TIME_STEP = 0.05
SOLVER_ITERATIONS = 100


class ModelStableFluids:

    def __init__(self, grid_width, grid_height):

        self.grid_width = grid_width
        self.grid_height = grid_height
        self.iteration_count = 0

        self.dt = SIMU_TIME_STEP
        self.diffusion_coef = DIFFUSION_COEF

        # Velocity tables
        self.table_velocity_x = self.create_table()
        self.table_velocity_y = self.create_table()

        self.table_velocity_temp_x = self.create_table()
        self.table_velocity_temp_y = self.create_table()

        # Scalar value tables
        self.table_value = self.create_table()
        self.table_value_temp = self.create_table()

        # Projection tables
        self.table_div = self.create_table()
        self.table_pressure = self.create_table()

        # ? init test zone

        cx = (self.grid_width + 1) / 2
        cy = (self.grid_height + 1) / 2

        for j in range(1, self.grid_height + 1):
            for i in range(1, self.grid_width + 1):

                x = (i - 0.5) / self.grid_width
                y = (j - 0.5) / self.grid_height

                self.table_velocity_x[j][i] = math.sin(math.pi * x) * math.cos(
                    math.pi * y
                )

                self.table_velocity_y[j][i] = -math.cos(math.pi * x) * math.sin(
                    math.pi * y
                )
        self.table_value[int(cy + 10)][int(cx)] = 5.0

        return

    # --------------------------------------------------
    # INITIALISATION
    # --------------------------------------------------

    def create_table(self):

        return [
            [0.0 for i in range(self.grid_width + 2)]
            for j in range(self.grid_height + 2)
        ]

    def clear_table(self, table):

        for j in range(self.grid_height + 2):
            for i in range(self.grid_width + 2):
                table[j][i] = 0.0

    # --------------------------------------------------
    # BOUNDARY CONDITIONS
    # --------------------------------------------------

    def set_boundary_conditions(self, computed_param, table):

        w = self.grid_width
        h = self.grid_height

        # Left and right
        for j in range(1, h + 1):

            if computed_param == 1:
                table[j][0] = -table[j][1]
                table[j][w + 1] = -table[j][w]

            else:
                table[j][0] = table[j][1]
                table[j][w + 1] = table[j][w]

        # Up and down
        for i in range(1, w + 1):

            if computed_param == 2:
                table[0][i] = -table[1][i]
                table[h + 1][i] = -table[h][i]

            else:
                table[0][i] = table[1][i]
                table[h + 1][i] = table[h][i]

        # Corners
        table[0][0] = 0.5 * (table[0][1] + table[1][0])

        table[0][w + 1] = 0.5 * (table[0][w] + table[1][w + 1])

        table[h + 1][0] = 0.5 * (table[h][0] + table[h + 1][1])

        table[h + 1][w + 1] = 0.5 * (table[h][w + 1] + table[h + 1][w])

    # --------------------------------------------------
    # LINEAR SOLVER
    # --------------------------------------------------

    def linear_solver(
        self, computed_param, table, table_temp, coef_a_x, coef_a_y, coef_c
    ):

        for iteration in range(SOLVER_ITERATIONS):

            for j in range(1, self.grid_height + 1):
                for i in range(1, self.grid_width + 1):

                    table[j][i] = (
                        table_temp[j][i]
                        + coef_a_x * (table[j][i - 1] + table[j][i + 1])
                        + coef_a_y * (table[j - 1][i] + table[j + 1][i])
                    ) / coef_c

            self.set_boundary_conditions(computed_param, table)

    # --------------------------------------------------
    # DIFFUSION
    # --------------------------------------------------

    def compute_diffusion_step(self):

        # Swap tables
        self.table_velocity_x, self.table_velocity_temp_x = (
            self.table_velocity_temp_x,
            self.table_velocity_x,
        )

        self.table_velocity_y, self.table_velocity_temp_y = (
            self.table_velocity_temp_y,
            self.table_velocity_y,
        )

        # Physical cell dimensions (unit square domain)
        dx = 1.0 / self.grid_width
        dy = 1.0 / self.grid_height

        coef_a_x = self.dt * self.diffusion_coef / (dx * dx)

        coef_a_y = self.dt * self.diffusion_coef / (dy * dy)

        coef_c = 1.0 + 2.0 * coef_a_x + 2.0 * coef_a_y

        # Horizontal diffusion
        self.linear_solver(
            1,
            self.table_velocity_x,
            self.table_velocity_temp_x,
            coef_a_x,
            coef_a_y,
            coef_c,
        )

        # Vertical diffusion
        self.linear_solver(
            2,
            self.table_velocity_y,
            self.table_velocity_temp_y,
            coef_a_x,
            coef_a_y,
            coef_c,
        )

    # --------------------------------------------------
    # ADVECTION
    # --------------------------------------------------

    def compute_advection_table(
        self, computed_param, source, destination, velocity_x, velocity_y
    ):

        # Convert physical displacement to cell displacement
        coef_x = self.dt * self.grid_width
        coef_y = self.dt * self.grid_height

        for j in range(1, self.grid_height + 1):
            for i in range(1, self.grid_width + 1):

                # Find the previous particle position
                prec_pos_x = i - coef_x * velocity_x[j][i]
                prec_pos_y = j - coef_y * velocity_y[j][i]

                # Bounding
                prec_pos_x = max(0.5, min(prec_pos_x, self.grid_width + 0.5))

                prec_pos_y = max(0.5, min(prec_pos_y, self.grid_height + 0.5))

                # Get the four surrounding cells
                i0 = int(prec_pos_x)
                i1 = i0 + 1

                j0 = int(prec_pos_y)
                j1 = j0 + 1

                # Relative distances for interpolation
                sx = prec_pos_x - i0
                sy = prec_pos_y - j0

                # Bilinear interpolation
                interpol = (
                    (1 - sx) * (1 - sy) * source[j0][i0]
                    + (1 - sx) * sy * source[j1][i0]
                    + sx * (1 - sy) * source[j0][i1]
                    + sx * sy * source[j1][i1]
                )

                destination[j][i] = interpol

        self.set_boundary_conditions(computed_param, destination)

    # --------------------------------------------------
    # VELOCITY ADVECTION
    # --------------------------------------------------

    def compute_advection_step(self):
        # Previous velocity
        self.table_velocity_x, self.table_velocity_temp_x = (
            self.table_velocity_temp_x,
            self.table_velocity_x,
        )

        self.table_velocity_y, self.table_velocity_temp_y = (
            self.table_velocity_temp_y,
            self.table_velocity_y,
        )
        # Horizontal velocity advection
        self.compute_advection_table(
            1,
            self.table_velocity_temp_x,
            self.table_velocity_x,
            self.table_velocity_temp_x,
            self.table_velocity_temp_y,
        )
        # Vertical velocity advection
        self.compute_advection_table(
            2,
            self.table_velocity_temp_y,
            self.table_velocity_y,
            self.table_velocity_temp_x,
            self.table_velocity_temp_y,
        )

    # --------------------------------------------------
    # SCALAR ADVECTION
    # --------------------------------------------------

    def compute_value_advection_step(self):
        self.table_value, self.table_value_temp = (
            self.table_value_temp,
            self.table_value,
        )

        self.compute_advection_table(
            0,
            self.table_value_temp,
            self.table_value,
            self.table_velocity_x,
            self.table_velocity_y,
        )

    # --------------------------------------------------
    # VELOCITY PROJECTION
    # --------------------------------------------------

    def project_velocity_step(self):

        w = self.grid_width
        h = self.grid_height

        # Reset pressure before solving
        self.clear_table(self.table_pressure)

        # Calculate divergence
        for j in range(1, h + 1):
            for i in range(1, w + 1):

                self.table_div[j][i] = -0.5 * (
                    (
                        self.table_velocity_x[j][i + 1]
                        - self.table_velocity_x[j][i - 1]
                    )
                    * w
                    + (
                        self.table_velocity_y[j + 1][i]
                        - self.table_velocity_y[j - 1][i]
                    )
                    * h
                )

        self.set_boundary_conditions(0, self.table_div)
        self.set_boundary_conditions(0, self.table_pressure)

        # Solve pressure equation
        coef_a_x = w * w
        coef_a_y = h * h
        coef_c = 2.0 * coef_a_x + 2.0 * coef_a_y

        self.linear_solver(
            0, self.table_pressure, self.table_div, coef_a_x, coef_a_y, coef_c
        )

        # Correct horizontal and vertical velocities
        for j in range(1, h + 1):
            for i in range(1, w + 1):

                self.table_velocity_x[j][i] -= (
                    0.5
                    * w
                    * (
                        self.table_pressure[j][i + 1]
                        - self.table_pressure[j][i - 1]
                    )
                )

                self.table_velocity_y[j][i] -= (
                    0.5
                    * h
                    * (
                        self.table_pressure[j + 1][i]
                        - self.table_pressure[j - 1][i]
                    )
                )

        self.set_boundary_conditions(1, self.table_velocity_x)

        self.set_boundary_conditions(2, self.table_velocity_y)

    # --------------------------------------------------
    # MAIN SIMULATION STEP
    # --------------------------------------------------

    def compute_main_simu_step(self):

        # 1. Diffuse velocity
        self.compute_diffusion_step()

        # 2. Project velocity
        self.project_velocity_step()

        # 3. Advect velocity
        self.compute_advection_step()

        # 4. Project velocity again
        self.project_velocity_step()

        # 5. Advect scalar values
        self.compute_value_advection_step()

        values = [
            value for row in self.table_value[1:-1] for value in row[1:-1]
        ]

        self.iteration_count += 1
        if self.iteration_count % 10 == 0:
            self.table_value[int(self.grid_height / 2 + 10)][
                int(self.grid_width / 2)
            ] += 5

        logInfo(f"Densité totale : {sum(values):.6f}")
        logInfo(f"Densité max : {max(values):.6f}")

        return [row[1:-1] for row in self.table_value[1:-1]]
