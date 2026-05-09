import carla, time

c = carla.Client("localhost", 2000)
c.set_timeout(10.0)
world = c.get_world()
vehicles = world.get_actors().filter("vehicle.*")
ego = list(vehicles)[0]
ego.set_autopilot(False)
time.sleep(1)
ego.apply_control(carla.VehicleControl(throttle=1.0, steer=0.3))
print("Crash incoming...")
time.sleep(3)