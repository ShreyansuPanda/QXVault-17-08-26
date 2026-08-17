import os 
with open('.env') as f: 
    for line in f: 
        if line.strip(): 
            print(line) 
