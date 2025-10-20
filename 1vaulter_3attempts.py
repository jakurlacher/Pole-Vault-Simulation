import random 
import time 
import msvcrt # keyboard input on Windows




class PoleVaultSimulation:
    def __init__(self):
        self.error = 0.0 
        self.run_duration = 8.0 #seconds
        self.start_time = None
        self.plant_timing_window = 0.60
        self.shoot_timing_window = 0.85
        self.key_counts = {'a' : 0, 'd' : 0}
        self.total_attempts = 0 
        self.successful_attempts = 0 
        self.expected_presses = 25 # Just get over this number! 

    def get_input(self):
        #Non-blocking keypress check
        if msvcrt.kbhit():
            key = msvcrt.getch().decode('utf-8').lower()
            return key
        return None

    def countdown(self,t):
        while t:
            mins, secs = divmod(t, 60)
            timer = '{:02d}:{:02d}'.format(mins,secs)
            print(timer, end='\r') # overwrite each second
            time.sleep(1)
            t -= 1
        


    def run_phase(self):
        print("\nRUN PHASE -- Balance using [A] and [D} keys!]")
        print("\nMORE KEY PRESSES -- MORE POWER!")
        print(f"Your run takes {self.run_duration:.0f} seconds...")
        run_countdown = False
        print("Starting in ... ")
        self.countdown(5)
        print("RUN! ")

        self.start_time = time.time()
        self.error= 0
        self.drift_direction = random.choice([-1,1])
        ramp_complete = False 
        self.key_counts = {'a': 0, 'd': 0}
        last_key = None
        same_key_streak = 0

        total_run_time = self.run_duration
        ramp_duration = 1
        target_error = 2.0 * self.drift_direction


        while time.time() - self.start_time < self.run_duration: # Keep the run simulation to self.run_duration


            key = self.get_input()
            elapsed = time.time() - self.start_time
            # Have a runtime countdown
            
            remaining = max(0, total_run_time - elapsed)
            # Move cursor up and overwrite previous two lines (if any)
            print("\033[F\033[F", end="")  # Move cursor up two lines (ANSI escape)
            print(f"Time Left: {remaining:4.1f}s")
            print(f"Error: {self.error:+.2f}")
            amount_changed = 3.0 # larger or smaller adjustments

            # Smooth ramp for first 0.5 seconds 
            if elapsed <= ramp_duration: 
                progress = elapsed / ramp_duration # 0 --> 1 over 0.5 seconds
                self.error = target_error * progress 
            else: 
                ramp_complete = True

            #Player Correction: 
            if key in ['a', 'd']:
                if key == last_key:
                    same_key_streak += 1
                else : 
                    same_key_streak = 0 
                    last_key = key
                correction_strength = 0.5 if same_key_streak < 4 else 0.2 # break up key presses after 4

                if key == 'a':
                    self.key_counts['a'] += 1
                    self.error -= correction_strength * amount_changed 
                elif key == 'd':
                    self.key_counts['d'] += 1
                    self.error += correction_strength * amount_changed 


            #Drift continues after ramp
            if ramp_complete:
                    # Persistent directional drift
                if random.random() < 0.05:
                    self.drift_direction *= -1  # rare flip
                drift = self.drift_direction * random.uniform(0.2, 0.6)
                self.error += drift
            #Clamp and display 
            self.error = max(-5, min(5, self.error)) # Can't go way out of bounds
        #    print(f"\rError: {self.error:+.2f}",end ="")
            time.sleep(0.2)


        #Scoring 
        a_presses = self.key_counts['a']
        d_presses = self.key_counts['d']
        ratio = min(a_presses, d_presses) / max(a_presses, d_presses) if (a_presses + d_presses) > 0 else 0

        run_accuracy = max(0, 1 - abs(self.error) / 5)
        balance_score = ratio
        final_run_score = (run_accuracy * 0.7) + (balance_score * 0.3)
        total_presses = a_presses + d_presses 
        print(f"\nRun phase complete! Final error: {self.error:+.2f}")
        if total_presses < self.expected_presses:
            print("\n⚠️ WARNING: You had low power!")
        print(f"A presses: {a_presses}, D presses: {d_presses}, Balance: {ratio:.2f}")
        
        if (total_presses < 10):
            print("❌ Not enough power!")
            return False, run_accuracy, total_presses
        elif abs(self.error) < 2.5:
            print("Congrats, you made it to the box!")
            return True, run_accuracy, total_presses
        else:
            print("❌ You REALLY Suck! You can't even run!")
            return False, run_accuracy, total_presses

    

    def plant_phase(self):
        print("\nPLANT PHASE -- Press [w] just as the timer hits 0.0!")
        self.countdown(3)
        phase_start = time.time()
        phase_duration = 2
        w_pressed_time = None

        while True:
            elapsed = time.time() - phase_start
            remaining = phase_duration - elapsed
            
            print(f"\rPlant in ... {remaining:4.2f}s", end="")
            key = self.get_input()
            if key == 'w':
                w_pressed_time = time.time()
                break
            if elapsed > phase_duration + self.plant_timing_window:
                break 
            time.sleep(0.01)


        #Evaluate timing 

        
        if w_pressed_time:
            timing_error = abs((phase_start + phase_duration) - w_pressed_time) # From 2 to 0 
            accuracy = max(0,1 - (timing_error) / self.plant_timing_window) # From 0 to 1 
            time_after_zero = w_pressed_time - (phase_start + phase_duration)

            if time_after_zero > 0.0 :
                print("\n❌ You missed your plant! Watch the box!")
                return False, 0.0

            if timing_error <= self.plant_timing_window:
                print("\nGood Plant Timing!")
                return True, accuracy
            else:
                print("\n❌ MISS -- Your Plant SUCKS!")
                return False, accuracy
        else:
            print("\n❌ MISS -- No Plant")
            return False, 0.0

    def shoot_phase(self):
        print("\n🚀 SHOOT PHASE — Press [W] right as the timer hits 0.0!")
        self.countdown(3)
        phase_start = time.time()
        phase_duration = 1.5
        w_pressed_time = None

        while True:
            elapsed = time.time() - phase_start
            remaining = phase_duration - elapsed

            print(f"\rShoot in... {remaining:4.2f}s", end="")
            key = self.get_input()
            if key == 'w':
                w_pressed_time = time.time()
                break

            if elapsed > phase_duration + self.shoot_timing_window:
                break

            time.sleep(0.01)

        # Evaluate timing
        

        if w_pressed_time:
            timing_error = abs((phase_start + phase_duration) - w_pressed_time) # From 2 to 0 
            accuracy = max(0, 1 - (timing_error / self.shoot_timing_window)) # From 0 to 1 

            time_after_zero = w_pressed_time - (phase_start + phase_duration)

            if time_after_zero > 0.0 :
                print("\n❌ You missed your shoot! That's supposed to be the easiest part!")
                return False, 0.0
            if timing_error <= self.shoot_timing_window:
                print("\n Nice Shoot!")
                return True, accuracy
            else:
                print("\n❌ MISS — Late or early shoot.")
                return False, accuracy 
        else:
            print("\n❌ MISS — No Shoot Input.")
            return False, 0.0


    def start(self):
        print("\n========== Welcome to the Pole Vault Simulator! ==========")
        print("\n\nThis game has three phases: run phase, plant phase, and shoot phase.")
        print("\nRUN PHASE:")
        print("Press the 'a' and 'd' keys rapidly during the run phase to build up power.")
        print("Pressing the keys will change your Error value towards negative for 'a' and towards positive for 'd'")
        print("Your error will randomly change -- press the keys to keep it close to zero!")
        print("\nPLANT PHASE:")
        print("You have a timer that runs to 0 seconds. Press 'w' right before the timer gets to 0.")
        print("DO NOT let the timer go all the down to 0 or you'll have missed your plant.")
        print("\nSHOOT PHASE:")
        print("Just like the plant phase, but with a slightly more generous timing window.")
        print("\nYour jump height is determined by if you had enough power in the run phase")
        print("and how small your error was in each of the three phases.")
        print("If your jump height is more than the bar height, you clear it. You have three attempts per bar.")
        print("Clear as many bars as you can. If successful, you will become the B1G Ten Champion.")
        print("\nPress any key to begin.")

        msvcrt.getch()
        bar_heights = [5.26, 5.41, 5.51, 5.56, 5.61, 5.66, 5.71]
        cleared_heights = []

        # Loop through each bar height
        for bar in bar_heights:
            print(f"\n=== Attempting Bar at {bar:.2f}m ===")
            success_this_bar = False
            # Three attempts per bar
            for attempt in range(1, 4):
                print(f"\n--- Attempt {attempt}/3 ---")
                self.total_attempts += 1 
                success = True
                success, run_accuracy, total_presses = self.run_phase()
                if not success:
                    time.sleep(2)
                    continue

                success, plant_accuracy = self.plant_phase()
                if not success:
                    time.sleep(2)
                    continue

                success, shoot_accuracy = self.shoot_phase()
                if not success:
                    time.sleep(2)
                    continue

               
                balance_factor = run_accuracy
                timing_factor = (plant_accuracy + shoot_accuracy) / 2.0
                press_factor = min(0.5 + (total_presses / self.expected_presses) * 0.5, 1.0) # penalize low power, 0.5 to 1 
                base_score = (3 * balance_factor + timing_factor) / 4.0
                sorting_hat =  base_score * press_factor # Scale for 0.05 to 1.0 
                # Sorting_hat has a minimum score of 0.23 and a maximum of 1.0 

                if sorting_hat < 0.30:
                    min_vault, max_vault = 5.34, 5.42
                elif sorting_hat < 0.40:
                    min_vault, max_vault = 5.42, 5.46
                elif sorting_hat < 0.50:
                    min_vault, max_vault = 5.46, 5.50
                elif sorting_hat < 0.60:
                    min_vault, max_vault = 5.50, 5.54
                elif sorting_hat < 0.70:
                    min_vault, max_vault = 5.54, 5.58
                elif sorting_hat < 0.80:
                    min_vault, max_vault = 5.58, 5.62
                elif sorting_hat < 0.90:
                    min_vault, max_vault = 5.62, 5.66
                else:
                    min_vault, max_vault = 5.66, 5.70


                noise = max(-0.05, min(0.02, random.gauss(-0.02, 0.03))) # Just change some digits
                #Reward great timing 
                if sorting_hat > 0.80:
                    vault_height = max_vault + noise
                else:
                    vault_height = min_vault + noise
                vault_height = round(vault_height, 3)


                self.successful_attempts += 1 
                power = min(total_presses / self.expected_presses, 1) # 0 to 1 

                print(f"Power: {(power * 100):.0f}%| Run Acc: {(run_accuracy * 100):.0f}% | Timing: {(timing_factor* 100):.0f}% | Sorting_hat: {(sorting_hat * 100):.0f}%")
                print(f"🎯 Vault Height: {vault_height:.2f}m vs Bar: {bar:.2f}m")

                # Check success
                if round(vault_height,2) >= round(bar,2):
                    print(f"✅ CLEARED {bar:.2f}m on Attempt {attempt}!")
                    cleared_heights.append(bar)
                    success_this_bar = True
                    break
                else:
                    print(f"❌ Missed {bar:.2f}m (Vault: {vault_height:.2f}m)")

            if not success_this_bar:
                print(f"\n❌❌❌ Three consecutive misses at {bar:.2f}m — eliminated.")
                break

        # Competition summary
        print("\n==============================")
       
        print("COMPETITION RESULTS")
        cody_potential = max(5.50 + random.gauss(0.02, 0.06), 5.52)
        cody_clear = max([h for h in bar_heights if h <= cody_potential])
        to_win = cody_clear + 0.05
        print("\nYour rival's a tough man. He always jumps 18. He consistently jumps higher.")
        print(f"You needed to clear {to_win:.2f}m to win.")
        if cleared_heights:
            print(f"\nHighest bar cleared: {max(cleared_heights):.2f}m")
            print(f"Total attempts: {self.total_attempts}")
            print(f"Successful attempts: {self.successful_attempts}")
            if max(cleared_heights) >= to_win:
                print("\n🏆 You're the B1G Ten Champ! Congratulations!") 
                print("Bathe in the light full in shimmering sheen and golden glory.")
            else:
                print("\nYou didn't win. You have failed at life. Go home with your head down.")
        else:                    #Situation when you no-height 
            print("\nNo bars cleared. Now that's real rough.")
            print("Four-time champion no-heighting at his last meet. You're Nathan Stone.")
            print("HOO HOO HOOSIERS! HOO HOO HOOSIERS! HOO WHO FUCKING SUCKS!")
        print("==============================")
        time.sleep(3)
        print("Press any key to exit.")
        time.sleep(1)
        msvcrt.getch()
'''
    # === DEBUG TEST BLOCK ===
# Comment this out again when you're done testing.
test_cases = [
    (0.8, 0.9, 0.9),  # good run, great timing
    (0.9, 0.3, 0.3),  # great run, bad timing
    (0.5, 0.9, 0.8),  # poor run, great timing
    (0.5, 0.3, 0.3), # Poor everything
    (0.65, 0.6, 0.5),  # average everything
    (0.9, 0.9, 0.9), # Great everything
    (1.0, 1.0, 1.0),  # perfect everything

]
 



for i, (run_accuracy, plant_accuracy, shoot_accuracy) in enumerate(test_cases, 1):
   # print(f"\n=== TEST CASE {i} ===")
    total_presses = 30 # arbitrary, can tweak if needed
    expected_presses = 25 # for maximal vault 
    balance_factor = run_accuracy
    timing_factor = (plant_accuracy + shoot_accuracy) / 2.0
    press_factor = min(0.5 + (total_presses / expected_presses) * 0.5, 1.0) # penalize low power, 0.5 to 1 
    base_score = (3 * balance_factor + timing_factor) / 4.0
    sorting_hat =  base_score * press_factor # Scale for 0.05 to 1.0 
    # Sorting_hat has a minimum score of 0.23 and a maximum of 1.0 

    print(f"Run: {run_accuracy:.2f}, Plant: {plant_accuracy:.2f}, Shoot: {shoot_accuracy:.2f}")
    print(f"Balance: {balance_factor:.2f}, Timing: {timing_factor:.2f}, Sorting_hat: {sorting_hat:.2f}")

    # Paste your weighted range code block here ↓

  
    if sorting_hat < 0.30:
        min_vault, max_vault = 5.34, 5.42
    elif sorting_hat < 0.40:
        min_vault, max_vault = 5.42, 5.46
    elif sorting_hat < 0.50:
        min_vault, max_vault = 5.46, 5.50
    elif sorting_hat < 0.60:
        min_vault, max_vault = 5.50, 5.54
    elif sorting_hat < 0.70:
        min_vault, max_vault = 5.54, 5.58
    elif sorting_hat < 0.80:
        min_vault, max_vault = 5.58, 5.62
    elif sorting_hat < 0.90:
        min_vault, max_vault = 5.62, 5.66
    else:
        min_vault, max_vault = 5.66, 5.70


    noise = max(-0.15, min(0.02, random.gauss(-0.02, 0.03)))
    #Reward perfect timing 
    if sorting_hat > 0.90:
        vault_height = max_vault + noise
    else:
        vault_height = min_vault + noise
    vault_height = round(vault_height, 3)
    print(f"→ Vault Height Estimate: {vault_height:.2f} m\n")
    
'''
if __name__ == "__main__":
    game = PoleVaultSimulation()
    game.start()