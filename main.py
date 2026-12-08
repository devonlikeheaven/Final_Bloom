#Final Bloom is a porgram that uses a cellular automata to simulate the growth of a flower based on light intensity in a virtual enviroment..
# I use pygame to create the flower that corresponds by gorwing,blooming, wilting, or decomposition in a gradiant of pink colors.
import numpy as np
import pygame
import math
import time
from collections import deque #this is used to collect and store the past 10 measurments from the light sensor

#%%
class light_sensor:

    def __init__(self):
        self.start_time = time.monotonic()#records when the sunlight has started
        self.day_length = 60

    def read(self):
        elapsed = time.monotonic() - self.start_time #gives number of seconds since the sunlight started

        phase = (elapsed % self.day_length) / self.day_length#resets every 60 seconds and caculates the current phase of the day (0-1) where 0 is midnight and 0.5 is noon

        sunlight = max(0, math.sin(2 * math.pi * phase)) #fake sunlight day & nighr
        noise = np.random.normal(0, 0.04)

        return float(np.clip(sunlight + noise, 0, 1)) #returns the value of the sunlight intensity between 0% - 100% with noises to create light flucuations

#sensor = light_sensor()

#while True:
  #  light = sensor.read()
    #print(f"Light intensity: {light * 100:.1f}%")
    #time.sleep(0.5)
#%%
class sig_processor: #reduces noise of sunlight sensor data by using avg of last 10 samples before is is processed by the cellular automata to determine if the flower should bloom or wilt

    def __init__(self, window_size=10):
        self.samples = deque(maxlen=window_size)

    def process(self, raw_signal):

        #stores the latest sample
        self.samples.append(raw_signal)

        #calculates the moving average
        filtered_signal = np.mean(self.samples)

        return float(filtered_signal)


#%%
class flower_power: #basiclly use npumy to create the required cellular automata that makes the digital flower bloom or die

    def __init__(self, size=100):
        self.size = size

        self.grid = np.zeros((size, size), dtype=np.uint8) #makes an empty grid &array of zeros to store the state of the cells
        self.age = np.zeros((size, size), dtype=int) #keeps track of long each cell has been in itc current state

        #geometry parameters for flowers
        self.petals = 5

        #makes the spatial coordinates for the grid- orgin is at center 
        y, x = np.indices((size, size))

        centre = size // 2

        x = x - centre
        y = y - centre

        #convert cartesian coordinates to polar coordinates
        self.radius = np.sqrt(x**2 + y**2)
        self.angle = np.arctan2(y, x)

        
        self.growth_field = ( #this is the equation t makes how the flower grows in a petal shape
            0.5 + 0.5 * np.cos(self.petals * self.angle)
        ) ** 2

        self.plant_seed()
#%%
    def plant_seed(self):
        self.grid.fill(0)
        self.age.fill(0)

        centre = self.size // 2

        #plant a 3 x 3 seed
        self.grid[
            centre-1:centre+2,
            centre-1:centre+2
        ] = 1
#%%
    def count_neighbours(self): #calculates the living (growing or blooming) neighbors of each cell in the grid

        living = (
            (self.grid == 1) | #finds living cells, true is equal to  for growing and 2 for blooing
            (self.grid == 2)
        ).astype(int)

        neighbours = np.zeros_like(living) #creates an arrau of zeros to store the living neighbors 

        for dy in [-1, 0, 1]: #examines all 8 cells surrounding each cell, excluding (0,0) which is the main cell
            for dx in [-1, 0, 1]:

                if dx == 0 and dy == 0:
                    continue

                neighbours += np.roll( #shifts the array in the x and y direction to count the totsl number of living cells
                    np.roll(living, dy, axis=0),
                    dx, axis=1
                )

        return neighbours
#%%
    def update(self, light):

        neighbours = self.count_neighbours()
        new_grid = self.grid.copy()

        random_values = np.random.random(
            self.grid.shape
        )

        #Growth
        growth_probability = light * (
            0.005 + 0.45 * self.growth_field
        )

        growth = (
            (self.grid == 0) &
            (neighbours >= 1) &
            #(neighbours <= 3) & ////prevnts empty cells from growing if they are too crowded 
            (neighbours <= 8) &
            (light > 0.4) &
            (self.radius < self.size * 0.42) &
            (random_values < growth_probability)
        )

        new_grid[growth] = 1

        #Blooming
        blooming = (
            (self.grid == 1) &
            (self.age > 12) &
            (light > 0.7) #only blooms if light intensity is greater than 70%
        )

        new_grid[blooming] = 2

        #Wilting
        wilting = (
            ((self.grid == 1) | (self.grid == 2)) & #this checks iif the cell is alive eg bloomimg or growing
            (light < 0.2) &#checks if sunglight is below 20%
            (random_values < 0.08) #RANDOM CHANCE OF WILTING TO MAKE IT NATURAL
        )

        new_grid[wilting] = 3

        #Decomposition
        decay = (
            (self.grid == 3) &
            (self.age > 20)
        )

        new_grid[decay] = 0

        # Preserve the central seed
        centre = self.size // 2
        new_grid[centre, centre] = 1

        changed = new_grid != self.grid #updates the ages of the cells

        self.age[changed] = 0
        self.age[~changed] += 1#increases the age of the unchanged cells by +1 using NOT opperator 

        self.grid = new_grid

#%%

class visualizer:#uses pygame and RPG color mapping to create a flower represenatation

    def __init__(self, size=100, scale=6):

        pygame.init()

        self.size = size
        self.scale = scale
        self.width = size * scale

        self.screen = pygame.display.set_mode(
            (self.width, self.width + 100)
        )

        pygame.display.set_caption("Final Bloom")

        self.font = pygame.font.SysFont("Arial", 18)

        self.colors = np.array([
            [18, 14, 24],      #for empty
            [100, 155, 105],   #for growing
            [245, 162, 203],   #for blooming
            [105, 60, 85]      #for wilting
        ], dtype=np.uint8)
#%%
    def draw(self, grid, light): #THIS CONVERTS THE numerical grid of the cellular automata into the actual flower

        self.screen.fill((18, 14, 24))

        #turnscellular states into colorss
        #pixels = self.colours[grid]

        pixels = self.colors[grid].copy()

        # Calculate distance from the flower centre
        y, x = np.indices(grid.shape)
        centre = self.size // 2

        radius = np.sqrt(
            (x - centre)**2 + (y - centre)**2
        )

        # Normalise distance
        distance = np.clip(
            radius / (self.size * 0.42), 0, 1
        )

        # Identify blooming cells
        blooming = grid == 2

        # Petal colour gradient
        inner_color = np.array([185, 45, 110]) #changing colors to be a pink grdiant
        outer_color = np.array([255, 210, 235])

        gradient = (
            inner_color +
            distance[:, :, None] *
            (outer_color - inner_color)
        )

        pixels[blooming] = gradient[blooming]

        #yellow center of flower
        flower_center = (
            (radius < self.size * 0.065) & #checks if a cell is within 6.5% of the grid's width from the flower center
            blooming #onlt blooming cells can be yellow 
        )

        pixels[flower_center] = [245, 195, 65]


        surface = pygame.surfarray.make_surface(
            pixels.transpose(1, 0, 2)
        )

        surface = pygame.transform.scale(
            surface,
            (self.width, self.width)
        )

        self.screen.blit(surface, (0, 0))

        ##code to show the % of sunlight 
        text = self.font.render(
            f"Light intensity: {light * 100:.1f}%",
            True,
            (255, 255, 255)
        )

        self.screen.blit(text, (20, self.width + 10))

        #light intensity bar background
        pygame.draw.rect(
            self.screen,
            (60, 60, 60),
            (20, self.width + 40, self.width - 40, 12)
        )

        #light intensity bar
        pygame.draw.rect(
            self.screen,
            (245, 190, 90),
            (
                20,
                self.width + 40,
                int((self.width - 40) * light),
                12
            )
        )

        instructions = self.font.render(
            "R: Plant seed | ESC: Exit",
            True,
            (180, 180, 180)
        )

        self.screen.blit(
            instructions,
            (20, self.width + 65)
        )

        pygame.display.flip()
#%%
def main():

    sensor = light_sensor()
    processor = sig_processor()
    #flower = flower_power()
    #visualize = Visualizer()
    flower = flower_power(size=200)
    visualize = visualizer(size=200, scale=3) #fixing petal resolution

    clock = pygame.time.Clock()

    running = True

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_r:
                    flower.plant_seed()

                if event.key == pygame.K_ESCAPE:
                    running = False

        #1. Signal acquisition
        raw_light = sensor.read()

        #2. Signal processing
        light = processor.process(raw_light)

        #3. Cellular automata
        flower.update(light)

        #4. Visualisation
        visualize.draw(flower.grid, light)

        #clock.tick(15)
        clock.tick(30)  #increase the frame rate to 30 FPS for smoother animation because I increased the number of cells and resolution

    pygame.quit()


if __name__ == "__main__":
    main()
