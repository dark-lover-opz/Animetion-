#!/bin/bash
# worker: takes the next shot from the list, every shot in its own process
cd /home/claude/p2; mkdir -p lock
for s in $(cat todo.txt); do mkdir lock/$s 2>/dev/null || continue; python3 rend.py $s 2>&1 | grep -v ontconf >> q.log; done
