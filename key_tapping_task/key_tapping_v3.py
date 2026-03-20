import time
from getkey import getkey, keys

def record_button_press():
    # Record the time when the button is pressed
    button_press_time = time.time()
    return button_press_time

def main():
    print("Press ← and → alternatively for 10 times as fast as you can! \nTrial ends automatically after 10 key taps. Pres Esc to exit the game. \n\n")
    now = int(time.time())
    with open(f'data/key_tapping_{now}.csv', 'a') as file:
        file.write(f'button,timestamp,trial\n')
        block = 1
        key_count = 0
        print('trial', block)
        while True:
            button = getkey()
            # Call the function to record button press time
            button_press_time = record_button_press()
            if button == keys.LEFT:
                key_count += 1
                print(key_count, "left")
                file.write(f'left,{button_press_time},{block}\n')
            elif button == keys.RIGHT:
                key_count += 1
                print(key_count, "right")
                file.write(f'right,{button_press_time},{block}\n')
            elif button == keys.SPACE:
                file.write(f'trial_end,{button_press_time},{block}\n')
                block = block + 1
                key_count = 0
                print('\ntrial', block)
            elif button == keys.ESCAPE:
                exit()
            else:
                key_count += 1
                print(key_count, "wrong key")
                file.write(f'wrong key,{button_press_time},{block}\n')
            
            if key_count >= 10:
                block = block + 1
                key_count = 0
                print('\ntrial', block)

# Example usage
if __name__ == "__main__":
    main()