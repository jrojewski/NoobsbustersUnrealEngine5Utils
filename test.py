"""Test script to print paths"""

import os

DIRNAME = 'Core'

corePath = os.getcwd()[:-7] + "Source\\Boink\\" + DIRNAME + "\\"

print(f'CorePath is: {corePath}') #debug

vsPath = os.getcwd()[:-7] + ".vs"

print(f'vsPath is: {vsPath}') #debug
