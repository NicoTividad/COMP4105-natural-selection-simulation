import tkinter as tk
import math
import random
from PIL import Image, ImageTk
Image.MAX_IMAGE_PIXELS = None

    # ------ variables------
        # ------ grid and environment setup
grid_cols = 10
grid_rows = 10
food_size = 14
food_amount = 15 # 80 high, 40 medium, 15 low
blob_amount = 10 # 10 for starting
max_blob_count = 100
blob_size = 50
grid_visible = "off"

        # controlling generation options
ticks_per_generation = 200 # 200 for proper tests
tick_speed = 1 # 50 normal, 20 fast, 1 max speed
max_generations = 50 # 50 for proper tests
current_generation = 1
current_tick = 0

         # evolution limits and trait
mutation_rate = 0.1
min_speed = 0.001
max_speed = 0.015
min_sense = 0.02
max_sense = 0.2
reproduction_threshold = 65
generation_log = []

    # ------ classes / functions -----
class Food():
    def __init__(self, name, norm_x, norm_y, image):
        self.name = name
        self.norm_x = norm_x # position relative to the window
        self.norm_y = norm_y
        self.image = image

        # draws the food on canvas at its scaled position that is relative to the window
    def draw(self, canvas, canvas_w, canvas_h):
        px = self.norm_x * canvas_w
        py = self.norm_y * canvas_h
        canvas.delete(self.name)
        canvas.create_image(px, py, image = self.image, tags = self.name)

        # returns the pixel location of the food
    def getLocation(self, canvas_w, canvas_h):
        return self.norm_x * canvas_w, self.norm_y * canvas_h
    
class Blob():
    def __init__(self, namep, norm_x, norm_y, angle):
        self.name = namep
        self.norm_x = norm_x
        self.norm_y = norm_y
        self.angle = angle
        self.speed = 0.005
        self.state = "moving"
        self.state_timer = 0
        self.move_duration = random.randint(40, 80) # how long the blob walks before turning
        self.turn_duration = random.randint(10, 30) # how long the blobs spends turning
        self.target_angle = self.angle
        self.turn_step = 0.0
        self.sense_range = 0.05
        self.energy = 100.0
        self.alive = True

        # draws the blob as a coloured circle with a line showing the direction facing forward
    def draw(self, canvas, canvas_w, canvas_h):
        px = self.norm_x * canvas_w # converts normaliksed coordinates into the pixel positions on the canvas
        py = self.norm_y * canvas_h
        r = int(80 + (self.speed - min_speed) / (max_speed - min_speed) * 175) # blob speed scales with red
        b = int(80 + (self.sense_range - min_sense) / (max_sense - min_sense) * 175) # blob sense range scales with blue
        r = max(0, min(255, r)) # keeps colour range between 0 to 255
        b = max(0, min(255, b))
        colour = f"#{r:02x}64{b:02x}" # determines final colour with a fixed green value of 64
        radius = blob_size * 0.4 # calculates circle radius from global 
        canvas.delete(self.name) # removes current drawing of this blob before drawing the new one
        canvas.create_oval(
            px - radius, py - radius, px + radius, py + radius,
            fill = colour, outline = "white", width = 1, tags = self.name
        )
        line_len = blob_size * 0.5 # line being drawn showing the forward direction of the blob
        lx = px + line_len * math.cos(self.angle) # works out  endpoint of  direction line using the blob's current angle
        ly = py + line_len * math.sin(self.angle)
        canvas.create_line(px, py, lx, ly, fill = "white", width = 2, tags = self.name) # makes white direction line from the cetnre of the blob outward

        # creates a child blob with a mutated speed and sense range from its parent's values
    def reproduce(self, child_name):
        new_speed = self.speed + random.uniform(-mutation_rate, mutation_rate) * self.speed # applies random mutation to parents speed, scaled by mutation rate
        new_speed = max(min_speed, min(max_speed, new_speed)) # ensures speed stays within allowed range
        new_sense = self.sense_range + random.uniform(-mutation_rate, mutation_rate) * self.sense_range # applies random mutation to parents sense range, scaled bymutation rate
        new_sense = max(min_sense, min(max_sense, new_sense)) # ensures speed stays within allowed range
        angle = random.uniform(0, 2 * math.pi) # child random starting direction
        child = Blob(child_name, 0.0, 0.0, angle) # mutated traits are passed to child
        child.speed = new_speed
        child.sense_range = new_sense
        child.state = "moving" # reset the child's state
        child.state_timer = 0
        child.energy = 100.0
        child.move_duration = random.randint(40, 80) # give child random walka nd turn timings
        child.turn_duration = random.randint(10, 30) 
        return child

        # checks if any food is close enough to eat
        # if it touches the food then that piece of food is removed and the blob gains energy
    def eatFood(self, food_list, canvas, canvas_w, canvas_h):
        if not self.alive: # dead blobs cant eat
            return food_list
        px = self.norm_x * canvas_w # work out blobs pixel position
        py = self.norm_y * canvas_h 
        for idx, food in enumerate(food_list): # check the distance to every food item on canvas
            fx, fy = food.getLocation(canvas_w, canvas_h)
            dist = math.sqrt((fx - px) ** 2 + (fy - py) ** 2) 
            if dist < blob_size * 0.5: # if food is tocuhing the blobs body radius, it gets ate
                canvas.delete(food.name) # remove food from canvas and from list
                del food_list[idx] 
                self.energy += 40.0 # add energy gained from the food 
                break # stop after eating one piece so only one is eaten per tick
        return food_list 

        # blob movement, including food chasing, wandering and energy loss calculated
    def move(self, food_list, canvas_w, canvas_h):
        if not self.alive: # dead blobs dont move
            return
        food = self.senseFood(food_list, canvas_w, canvas_h) # checks if any food is within sensing distance
        if food is not None: # if food is near, steer towards it using left and right sensors
            px = self.norm_x * canvas_w # calculate current pixel position and food's pixel position
            py = self.norm_y * canvas_h
            fx, fy = food.getLocation(canvas_w, canvas_h) 
            offset = blob_size * 0.4 # offset distance for placing the two virtual sensors on either side 
            right_sx = px + offset * math.sin(self.angle) # right sensor position
            right_sy = py - offset * math.cos(self.angle)
            left_sx = px - offset * math.sin(self.angle) # left sensor position
            left_sy = py + offset * math.cos(self.angle)
            dist_right = math.sqrt((fx - right_sx) ** 2 + (fy - right_sy) ** 2) # measure how far the food is from each sensor
            dist_left = math.sqrt((fx - left_sx) ** 2 + (fy - left_sy) ** 2) 
            if abs(dist_right - dist_left) < dist_left * 0.1: # turns towards whichever sensor is closer to the food
                pass
            elif dist_right < dist_left: # if food is closer to right, rotate slightly clockwise
                self.angle -= 0.05
            elif dist_left < dist_right: # if food is closer to left, rotate slightly anticlockwise
                self.angle += 0.05
            self.norm_x += self.speed * math.cos(self.angle) # move forward in the current direction
            self.norm_y += self.speed * math.sin(self.angle)
            if self.norm_x > 1.0: self.norm_x = 0.0 # if the blob reaches the edge of the canvas, it appears on the other side of the screen
            if self.norm_x < 0.0: self.norm_x = 1.0
            if self.norm_y > 1.0: self.norm_y = 0.0
            if self.norm_y < 0.0: self.norm_y = 1.0
            self.energy -= (0.2 + self.speed * 20 + self.sense_range * 1.5) # energy cost grows with speed and sense range, so faster and wider sensor blobs burn more
            if self.energy <= 0.0: # blobs dies if energy reaches zero
                self.alive = False 
            return
        self.state_timer += 1 # if no food is in range, random wandering occurs using 'move' and 'turn' states
        if self.state == "moving":
            if self.state_timer >= self.move_duration: # switch to turning state and randomises next angle to rotate to
                self.state = "turning"
                self.state_timer = 0 
                self.target_angle = random.uniform(0, 2 * math.pi) # random angle to rotate towards
                diff = (self.target_angle - self.angle + math.pi) % (2 * math.pi) - math.pi # works out shortest rotation direction between the current and target angle
                self.turn_step = diff / self.turn_duration # split rotation into small steps spread over the turn direction
            else:
                self.norm_x += self.speed * math.cos(self.angle) # walking forward 
                self.norm_y += self.speed * math.sin(self.angle)
                if self.norm_x > 1.0: self.norm_x = 0.0 # if blob reaches end of screen, appear on other side of screen
                if self.norm_x < 0.0: self.norm_x = 1.0 
                if self.norm_y > 1.0: self.norm_y = 0.0
                if self.norm_y < 0.0: self.norm_y = 1.0
        elif self.state == "turning": #
            if self.state_timer >= self.turn_duration: # after turning has finished, blob carries on moving forward
                self.angle = self.target_angle 
                self.state = "moving"
                self.state_timer = 0
            else:
                self.angle += self.turn_step # rotates a small amount towards the target angle
        self.energy -= (0.2 + self.speed * 20 + self.sense_range * 1.5) # apply energy loss for tick of wandering
        if self.energy <= 0.0:
            self.alive = False
        
        # looks for the closest piece food within the sense range
    def senseFood(self, food_list, canvas_w, canvas_h):
        px = self.norm_x * canvas_w
        py = self.norm_y * canvas_h
        sense_px = self.sense_range * canvas_w
        nearest = None
        nearest_dist = sense_px
        for food in food_list:
            fx, fy = food.getLocation(canvas_w, canvas_h)
            dist = math.sqrt((fx - px) ** 2 + (fy - py) ** 2)
            if dist < nearest_dist:
                nearest_dist = dist
                nearest = food
        return nearest

        # draws the sense radius 
    def drawSenseRadius(self, canvas, canvas_w, canvas_h):
        if not self.alive:
            canvas.delete(self.name + "_sense")
            return
        canvas.delete(self.name + "_sense")
        px = self.norm_x * canvas_w
        py = self.norm_y * canvas_h
        r = self.sense_range * canvas_w
        canvas.create_oval(px - r, py - r, px + r, py + r, outline = "#aaaaff", dash = (4, 4), tags = self.name + "_sense")

        # returns the pixel location of the blob
    def getLocation(self, canvas_w, canvas_h):
        return self.norm_x * canvas_w, self.norm_y * canvas_h

def drawGrid(canvas, canvas_w, canvas_h, visible="on"):
    if visible == "off":
        return
    canvas.delete("grid")
        # draws the 10x10 grid lines so the cells are visible
        # shade the outer ring (col 0 / row 0 ) to show agent spawn zone

    cell_w = canvas_w / grid_cols
    cell_h = canvas_h / grid_rows

        # gathers all cells that are on the outer border
    outer_cells = set()
    for c in range(grid_cols):
        outer_cells.add((c,0))  # top row
        outer_cells.add((c, grid_rows-1)) # bottom row
    for r in range(grid_rows):
        outer_cells.add((0, r)) # left col
        outer_cells.add((grid_cols-1, r)) # right col

        # all outer cells are coloured in light grey
    for (c, r) in outer_cells:
        x0 = c * cell_w
        y0 = r * cell_h
        canvas.create_rectangle(x0, y0, x0 + cell_w, y0 + cell_h, fill = "#e8e8e8", outline = "", tags = "grid")

        #draw grid lines over the shading
    for col in range(grid_cols+1):
        x = col * cell_w
        canvas.create_line(x, 0, x, canvas_h, fill = "#cccccc", tags = "grid")
    for row in range(grid_rows+1):
        y = row * cell_h
        canvas.create_line(0, y, canvas_w, y, fill = "#cccccc", tags = "grid")

    canvas.tag_lower("grid") # brings the grid to the back of the canvas


def createFood(canvas, food_image, canvas_w, canvas_h):
        # spawn food items random across the inner 8x8 grid
    food_list = []
    cell_w = canvas_w / grid_cols
    cell_h = canvas_h / grid_rows
    margin = food_size // 2

    for i in range(food_amount):
        col = random.randint(1, 8) # pick a random inner cell, skipping the outer ring
        row = random.randint(1, 8)

            # place food randomly inside the specific cell with a small margin
        x = col * cell_w + random.randint(margin, int(cell_w) - margin)
        y = row * cell_h + random.randint(margin, int(cell_h) - margin)

            # scales the coordinates to the window resolution
        norm_x = x / canvas_w
        norm_y = y / canvas_h

        food = Food(f"Food{i}", norm_x, norm_y, food_image)
        food.draw(canvas, canvas_w, canvas_h)
        food_list.append(food)

    return food_list

def createBlobs(canvas, canvas_w, canvas_h): # four corner points of the inner grid area
    corners = [
        (0.5 / grid_cols, 0.5 / grid_rows),
        ((grid_cols - 0.5) / grid_cols, 0.5 / grid_rows),
        ((grid_cols - 0.5) / grid_cols, (grid_rows - 0.5) / grid_rows),
        (0.5 / grid_cols, (grid_rows - 0.5) / grid_rows),
    ]
    sides = [] # lists the four sides of the inner grid with their lengths
    for i in range(4): # j is the next corner, wrapping back to the first when we reach the end
        j = (i + 1) % 4 # measure how far apart corners are
        dx = (corners[j][0] - corners[i][0]) * canvas_w
        dy = (corners[j][1] - corners[i][1]) * canvas_h
        length = (dx ** 2 + dy ** 2) ** 0.5 # work out length of side between them
        sides.append((corners[i], corners[j], length))

        # spread blobs evenly around the perimeter
    total = sum(s[2] for s in sides)  # perimeter length
    spacing = total / blob_amount # calculate space between each blob

        
    blob_list = []
    for i in range(blob_amount): # work out which side the blob sits on, then find the exact point along that side
        dist = i * spacing # how far around the perimeter this blob should go
        for (start, end, length) in sides: 
            if dist <= length: # if distance fits inside this side, place blob here
                t = dist / length if length > 0 else 0 # t is how far along the side the bob sits, from 0 at the start of 1 at the end
                norm_x = start[0] + t * (end[0] - start[0]) # mix corner points using t to get spawn position
                norm_y = start[1] + t * (end[1] - start[1])
                break
            dist -= length # blob is past this side, take length off and check next one

            # make each blob face towards the centre of the canvas
        dx = 0.5 - norm_x # work out direction from blob to middle of canvas
        dy = 0.5 - norm_y
        facing_angle = math.atan2(dy, dx) # find angle the bob can use 
        blob = Blob(f"Blob{i}", norm_x, norm_y, facing_angle) # create blob and draw it onto canvas
        blob.draw(canvas, canvas_w, canvas_h)
        blob_list.append(blob)

    return blob_list

     # redraws everything when the window is resized
def onResize(event, canvas, food_list, blob_list):
    canvas_w = event.width
    canvas_h = event.height

    drawGrid(canvas, canvas_w, canvas_h, visible=grid_visible)

    for food in food_list:
        food.draw(canvas, canvas_w, canvas_h)
    for blob in blob_list:
        blob.draw(canvas, canvas_w, canvas_h)
        blob.drawSenseRadius(canvas, canvas_w, canvas_h)

def loadImage(path, size): 
    # thumbnail()  handles very large images before resizing
    img = Image.open(path).convert("RGBA")
    img.thumbnail((size * 10, size * 10), Image.LANCZOS) # downsize first
    img = img.resize((size, size), Image.LANCZOS) # RESIZE
    return ImageTk.PhotoImage(img)

    # live population, average speed, and average radius drawn on the canvas
def drawStats(canvas, blob_list):
    canvas.delete("stats")
    alive_blobs = [b for b in blob_list if b.alive]
    if len(alive_blobs) == 0:
        return
    avg_speed = sum(b.speed for b in alive_blobs) / len(alive_blobs)
    avg_sense = sum(b.sense_range for b in alive_blobs) / len(alive_blobs)
    population = len(alive_blobs)
    stats_text = f"Population: {population}    Avg speed: {avg_speed:.4f}    Avg sense: {avg_sense:.3f}"
    canvas.create_text(10, 35, anchor="nw", text=stats_text, fill="black", font=("Arial", 13), tags="stats")

     # current generation and tick speed drawn in corner of screen aswell
def drawGenerationInfo(canvas, generation, tick):
    canvas.delete("gen_info")
    canvas.create_text(10, 10, anchor="nw", text=f"Generation: {generation}  Tick: {tick}", fill="black", font=("Arial", 14), tags="gen_info")

    # all surviving blobs are placed back on the respawn perimeter for the next generation
def respawnOnPerimeter(blob_list, canvas, canvas_w, canvas_h):
    corners = [
        (0.5 / grid_cols, 0.5 / grid_rows),
        ((grid_cols - 0.5) / grid_cols, 0.5 / grid_rows),
        ((grid_cols - 0.5) / grid_cols, (grid_rows - 0.5) / grid_rows),
        (0.5 / grid_cols, (grid_rows - 0.5) / grid_rows),
    ]
    sides = [] # calculates the perimeter, same as createBlobs' version
    for i in range(4):
        j = (i + 1) % 4
        dx = (corners[j][0] - corners[i][0]) * canvas_w
        dy = (corners[j][1] - corners[i][1]) * canvas_h
        length = (dx ** 2 + dy ** 2) ** 0.5
        sides.append((corners[i], corners[j], length))

    total = sum(s[2] for s in sides)
    count = len(blob_list)
    spacing = total / count if count > 0 else total

    for i, blob in enumerate(blob_list):
        dist = i * spacing # finds this blobs point on the respawn perimeter
        for (start, end, length) in sides:
            if dist <= length:
                t = dist / length if length > 0 else 0
                blob.norm_x = start[0] + t * (end[0] - start[0])
                blob.norm_y = start[1] + t * (end[1] - start[1])
                break
            dist -= length

            # face the blob towards the centre
        dx = 0.5 - blob.norm_x
        dy = 0.5 - blob.norm_y
        blob.angle = math.atan2(dy, dx)

    # ends generation and calculates reproduction and resets the world
def endGeneration(canvas, blob_list, food_list, food_image, canvas_w, canvas_h):
    global current_generation, current_tick

        # clear all existing visuals from the canvas
    for blob in blob_list: # removes each blob  and sense circle from screen
        canvas.delete(blob.name)
        canvas.delete(blob.name + "_sense")
    for food in food_list: # remove every food from screen
        canvas.delete(food.name)

        # blobs that meet the energy requirement are counted as survivors
    survivors = [b for b in blob_list if b.alive and b.energy >= reproduction_threshold] # 

    new_blob_list = []
    if len(survivors) == 0: # if the last remaining blobs die, restart the next generation with a fresh population
        new_blob_list = createBlobs(canvas, canvas_w, canvas_h)
    else:
        blob_index = 0 # each survivor produces one mutated child
        for parent in survivors:
            parent.energy = 100.0 # reset parent so new generation starts fresh
            parent.state = "moving"
            parent.state_timer = 0
            new_blob_list.append(parent)
            blob_index += 1 # create child with mutated traits and add to list
            child = parent.reproduce(f"Blob{blob_index}")
            new_blob_list.append(child)
            blob_index += 1
        for i, blob in enumerate(new_blob_list): # renaming blob so numbering is in order
            blob.name = f"Blob{i}"
        if len(new_blob_list) > max_blob_count: # caps the population to the max value stated from the variables
            new_blob_list.sort(key=lambda b: b.energy, reverse=True) # keep only strongest blobs by sorting on energy and cutting list
            new_blob_list = new_blob_list[:max_blob_count]
            for i, blob in enumerate(new_blob_list):
                blob.name = f"Blob{i}"
        random.shuffle(new_blob_list) # shuffles the blob list so parents and their respective child aren't right next to each other
        for i, blob in enumerate(new_blob_list): # rename again after shufflign to keep names in order
            blob.name = f"Blob{i}"
        respawnOnPerimeter(new_blob_list, canvas, canvas_w, canvas_h) # place every blob again back around periemter and draw them
        for child in new_blob_list:
            child.draw(canvas, canvas_w, canvas_h)

        # record stats for this generation
    generation_log.append({ # save generation number, population, avg speed and avg sense speed for analysis 
        "generation": current_generation,
        "population": len([b for b in new_blob_list if b.alive]),
        "avg_speed": sum(b.speed for b in new_blob_list) / len(new_blob_list),
        "avg_sense": sum(b.sense_range for b in new_blob_list) / len(new_blob_list),
    })

    current_generation += 1
    current_tick = 0

        # spawn new food items for the next generation
    new_food_list = createFood(canvas, food_image, canvas_w, canvas_h)
    return new_blob_list, new_food_list

    # main simulation loop that runs every tick
def gameLoop(canvas, blob_list, food_list, food_image):
    global current_tick, current_generation

    canvas_w = canvas.winfo_width()
    canvas_h = canvas.winfo_height()

    current_tick += 1
    drawGenerationInfo(canvas, current_generation, current_tick)
    drawStats(canvas, blob_list)

        # if tick reaches max ticks for the generation, the generation ends
    if current_tick >= ticks_per_generation:
        blob_list, food_list = endGeneration(canvas, blob_list, food_list, food_image, canvas_w, canvas_h)
            # stop the simulation once the final generation has ended
        if current_generation > max_generations:
            canvas.winfo_toplevel().destroy()
            return
        canvas.after(tick_speed, gameLoop, canvas, blob_list, food_list, food_image)
        return
        
        # updates every blob that is alive for the current tick
    for blob in blob_list:
        if not blob.alive:
            continue
        blob.move(food_list, canvas_w, canvas_h)
        food_list = blob.eatFood(food_list, canvas, canvas_w, canvas_h)
        blob.draw(canvas, canvas_w, canvas_h)
        blob.drawSenseRadius(canvas, canvas_w, canvas_h)

        #  prepares the next tick
    canvas.after(tick_speed, gameLoop, canvas, blob_list, food_list, food_image)

    # runs a single full simulation (this is used in the exp-runner.py file)
def runOnce(food_count, seed):
    global current_generation, current_tick, food_amount, generation_log 
    random.seed(seed) # resets global variables so each run starts clean
    current_generation = 1
    current_tick = 0
    generation_log = []
    food_amount = food_count

        # build the window and canvas
    root = tk.Tk() # create main window
    root.title("Natural Selection Simulation")
    root.geometry("800x800")
    root.state("zoomed")

    canvas = tk.Canvas(root, bg="white") # white canvas
    canvas.pack(fill=tk.BOTH, expand=True)

    root.update() # updates canvas window size
    canvas_w = canvas.winfo_width()
    canvas_h = canvas.winfo_height()

    food_image = loadImage("sprites/food.png", food_size) # loads food sprite and keeps a reference on canvas so it stays visible
    canvas.food_image = food_image

        # sets up the starting world
    drawGrid(canvas, canvas_w, canvas_h, visible=grid_visible)
    food_list = createFood(canvas, food_image, canvas_w, canvas_h)
    blob_list = createBlobs(canvas, canvas_w, canvas_h)

        # redraw everything if the window gets resized
    canvas.bind("<Configure>", lambda e: onResize(e, canvas, food_list, blob_list)) 

        # start simulation and run tkinter event loop
    gameLoop(canvas, blob_list, food_list, food_image)
    root.mainloop()

    return generation_log

    # running the simulation manually through this file
def main():
    root = tk.Tk()
    root.title("COMP4105 - Intelligent Agents Natural Selection Coursework")
    root.geometry("800x800")
    root.state("zoomed")
    root.resizable(True,True)

    canvas = tk.Canvas(root, bg = "white")
    canvas.pack(fill= tk.BOTH, expand=True)

    root.update()
    canvas_w = canvas.winfo_width()
    canvas_h = canvas.winfo_height()

        # loading and scaling the food image down
    food_image = loadImage("sprites/food.png", food_size)
    canvas.food_image = food_image # referencing food image so python's garbage collector doesn't delete it

    drawGrid(canvas, canvas_w, canvas_h, visible=grid_visible)
    food_list = createFood(canvas, food_image, canvas_w, canvas_h)
    blob_list = createBlobs(canvas, canvas_w, canvas_h)

    canvas.bind("<Configure>", lambda e: onResize(e, canvas, food_list, blob_list))

    gameLoop(canvas, blob_list, food_list, food_image)

    # loop for the Tkinter window
    root.mainloop()
 
    # runs the simulation manually if you run this file
if __name__ == "__main__":
    main()