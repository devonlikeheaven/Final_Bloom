Final Bloom-----------------------------------------------------------------------------------------------------------------------------------------------
A digital flower that responds to simulated light.

1. Introduction--------------------------------------------------------------------------------------------------------------------------------------------

My project is a virtual flower that responds to simulated sunlight by growing, blooming, withering, and decaying. One of the objectives of this project was to 
create organic looking patterns by utilizing cellular automation and creating an environment that responds to a signal with rules in Python. My signal is continuously
generated sunlight whose intensity affects a flower simulation. Another objective of this project was to show how external signals can affect digital enviroments.

How can digitally simulated sunlight be used as an input signal, and then processed with cellular automation to produce a responsive growing flower?

2. Background------------------------------------------------------------------------------------------------------------------------------------------------

After creating a tangible blooming flower for my soft robotics class, I was inspired to create a digital one. When I first started creating this project, I begin searching for similar projects that have already been completed. I found two projects on GitHub that were similar, Studying Growth by GreyDanus and Cellular Automata by NicolasPP. Going through these projects helped me decided how to create cellular automation with the number of states I wanted and how to form the petal shapes. I decided on using simulated sunlight to mimic the photosynthesis process plants naturally undergo.


3. Implementation---------------------------------------------------------------------------------------------------------------------------------------------
   
---3.1 System Architecture

I programmed the project in Python using NumPy and Pygame. My program consisted of four classes, each responsible
for a different part of the simulation. The program architecture has this sequence: SIMULATED SUNLIGHT -> SIGNAL PROCESSING -> 
CELLULAR AUTOMATION -> VISUALIZATION, with the main function wrapping all four of these classes into a continuous loop that updates the simulation. 

 
---3.2 Signal Processing

The input signal for my project is simulated sunlight. I generated this signal using a sinusoidal function to imitate a repeating day-night cycle lasting 60 seconds.

I calculate elapsed time using Python’s monotonic clock and a modulo operator to repeat the day-night cycle. I generated the faux sunlight signal using the following equation: sunlight = max(0, math.sin(2 * math.pi * phase)). For 'nighttime', I removed the negative portion of the sinusoidal function to represent the absence of sunlight. To imitate natural sunlight, I added Gaussian noise to the simulated sunlight signal. The result is clipped between 0 and 1, which represents sunlight intensity from 0% to 100%.

The sig_processor uses a moving-average filter to reduce fluctuations in the input signal and a deque to store the 10 most recent sunlight samples and calculate their average. This creates a finite impulse response (FIR) low-pass filter that prevents the cells from changing too quickly; however, it also introduces a slight delay.


---3.3 Cellular Automata

The simulation begins with a small cluster of living cells at the center of the grid, representing the flower's seed.
For my cellular automaton, I used a Moore neighborhood, in which each cell interacts with its eight surrounding neighbors, including horizontal, vertical, and diagonal neighbors.
Although Conway’s Game of Life also utilizes a Moore neighborhood, I chose not to follow Conway’s traditional rules of birth, survival, and death. Instead, I developed a custom set of rules that incorporates four cellular states, simulated sunlight intensity, cellular age, and probability. This allowed me to simulate the different stages of a flower’s life cycle rather than limiting cells to binary living/dead states.
By using Moore's neighborhood, the flower can grow diagonally, horizontally, and vertically- creating a much more organic result.
The count_neighbours() method identifies living cells and counts the number of living neighbors surrounding each cell.
NumPy’s roll() function shifts the array in eight directions, allowing the neighboring cells to be counted efficiently.
The cellular automaton uses the processed sunlight signal, the number of living neighbors, each cell's age, and randomly generated probabilities to determine its next state.

The main rules are:
Growing: Empty cells can become growing cells when they are adjacent to living cells, and sufficient sunlight is available.
Blooming: Growing cells can transition into blooming cells after reaching a certain age and receiving sufficient sunlight.
Withering: Living cells have a probability of withering when sunlight intensity becomes low.
Decaying: Withering cells return to an empty state after a specified period.

A single living cell is left at the center of the grid, so the flower can regenerate if given sunlight. 
To keep track of which cells remained unchanged, I used a separate age array. When a cell changes state, its age is reset.
Initially, the flower grew outward without a distinct petal structure. By adding a directional growth equation using polar coordinates and a cosine function (self.growth_field = (0.5 + 0.5 * np.cos(self.petals * self.angle)) ** 2), I was able to manipulate the flower to grow in 5 directions, creating 5 petals. The directional growth equation also influences where new cells appear. A radial limit stops the flower from growing forever. Adding randomness creates a more natural-looking flower, rather than perfect radial symmetry. 


---3.4 Interface Design

Pygame is used to visualize the cellular automaton in real time. The visualizer class converts the numerical states of the cells into RGB colors.
I selected green to represent growth, pink (my favorite color) to represent blooming, and a dark grey-pink to represent withering. A dark purple background represents empty cells.

I added a radial color gradient to the blooming cells for (once again) a more organic, natural appearance. Cells closer to the center of the flower are darker pink, while cells farther from the center are lighter pink, with a yellow center.
The interface displays the processed sunlight intensity as a percentage and a horizontal bar graph. 
As sunlight increases, the flower begins growing and eventually blooms. As sunlight decreases, the flower begins to wither and decay. When sunlight returns, the flower can regenerate.

The user can also press R to reset the flower or ESC to exit the simulation.


4. Results---------------------------------------------------------------------------------------------------------------------------------------------------
Demo Video: https://youtu.be/bmMfqduGFyc

My project was done using

Picture 1: First flower attempt without directional petal growth and color gradiation added.
<img width="1003" height="1042" alt="image" src="https://github.com/user-attachments/assets/c8eb9b88-be33-4881-a5e9-f5d8385873d2" />

Picture 2: Second flower attempt without color gradiation added.
<img width="1252" height="1136" alt="image" src="https://github.com/user-attachments/assets/72ca5e26-d973-42a0-beb9-261046c8961e" />

Picture 3: Flower in its growing state
<img width="277" height="262" alt="Screenshot 2026-12-09 154921" src="https://github.com/user-attachments/assets/278cf116-be7a-48c1-8ede-06f07b8aa1d1" />

Picture 4: Flower transitioning from growing to blooming states. 
<img width="909" height="981" alt="image" src="https://github.com/user-attachments/assets/ce09c966-7a4e-49ed-ab06-8752729f8501" />

Picture 5: Flower in full bloom state
<img width="711" height="867" alt="image" src="https://github.com/user-attachments/assets/c648ddf2-4833-41cd-862e-3245cc5dd268" />

Picture 6: Flower in Withering state
<img width="975" height="1010" alt="image" src="https://github.com/user-attachments/assets/d5ae8922-c062-4c45-a4dc-179e691360ab" />


6. Reflection------------------------------------------------------------------------------------------------------------------------------------------------

Overall, I created a digital flower that responds to simulated environmental conditions through growth, blooming, withering, and decay.
One of the main challenges of this project was creating a recognizable flower using cellular automata. My initial implementation produced a more irregular structure because the cells had no preferred growth directions. Introducing a directional growth field allowed me to create a more defined petal structure while maintaining probabilistic cellular growth.

One limitation of this project is the simulated sunlight; I partially compensated by adding noise and filtering to see how the data affects my digital system's behavior. In future work, adding a physical sensor (such as an IR sensor) would provide more realistic data for my simulation to respond to. 
I also think adding additional inputs, such as a humidity or temperature sensor, would let me explore how this flower responds to multiple signals. 


7. References-------------------------------------------------------------------------------------------------------------------------------------------------
   
https://github.com/greydanus/studying_growth
https://github.com/NicolasPP/Cellular-Automata
https://numpy.org/doc/
https://www.pygame.org/docs/
