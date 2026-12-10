import math
import cflib.crtp
from cflib.crazyflie import Crazyflie
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie
from cflib.positioning.position_hl_commander import PositionHlCommander

FLY_ENABLED = False

URI = "radio://0/80/2M/E7E7E7E7E7" 

START_X = 0.0
START_Y = 0.0

HEIGHT = 0.40          # m
SPEED = 0.12           # m/s
GRAPH_LENGTH = 1.00    # m in X direction
AMPLITUDE = 0.18       # m in Y direction
NUMBER_OF_POINTS = 30  # more points make the curve smoother


def graph_y(x):
    """Return the Y offset for the graph at distance x from its start. """
    return AMPLITUDE * math.sin(2 * math.pi * x / GRAPH_LENGTH)

    # return AMPLITUDE * (2 * x / GRAPH_LENGTH - 1) ** 2  # U-shaped parabola
    # return AMPLITUDE * math.cos(2 * math.pi * x / GRAPH_LENGTH)  # cosine


def make_points():
    """Turn the graph into a list of X/Y waypoints."""
    points = []
    for i in range(NUMBER_OF_POINTS + 1):
        x = GRAPH_LENGTH * i / NUMBER_OF_POINTS
        y = graph_y(x)
        points.append((START_X + x, START_Y + y))
    return points


def main():
    points = make_points()
    print("Planned graph waypoints:")
    for point in points:
        print(point)

    if not FLY_ENABLED:
        return

    cflib.crtp.init_drivers()
    with SyncCrazyflie(URI, cf=Crazyflie(rw_cache="./cache")) as scf:
        print("Connected. Tracing the graph.")
        with PositionHlCommander(
            scf,
            x=START_X,
            y=START_Y,
            z=0.0,
            default_height=HEIGHT,
            default_velocity=SPEED,
            controller=PositionHlCommander.CONTROLLER_PID,
        ) as commander:
            for x, y in points[1:]:  # The first point is the current start.
                commander.go_to(x, y, HEIGHT, SPEED)


if __name__ == "__main__":
    main()
