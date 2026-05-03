# AI Learning Planner + Execution Multi-Agent System (Full Version)
# Features:
# - Goal-driven learning plan generation
# - Task decomposition
# - Execution tracking
# - Simple memory system
# - Extensible for LLM integration

import time
import queue
import threading
from typing import Dict, Any, List

# ---------------------- Message Bus ----------------------
class MessageBus:
    def __init__(self):
        self.queues: Dict[str, queue.Queue] = {}

    def register(self, name):
        self.queues[name] = queue.Queue()

    def send(self, target, message):
        if target in self.queues:
            self.queues[target].put(message)

    def receive(self, name):
        try:
            return self.queues[name].get(timeout=1)
        except queue.Empty:
            return None

# ---------------------- Memory ----------------------
class Memory:
    def __init__(self):
        self.data = []

    def add(self, item):
        self.data.append(item)

    def get_all(self):
        return self.data

# ---------------------- Base Agent ----------------------
class Agent(threading.Thread):
    def __init__(self, name, bus, memory):
        super().__init__(daemon=True)
        self.name = name
        self.bus = bus
        self.memory = memory
        self.running = True
        self.bus.register(name)

    def run(self):
        while self.running:
            msg = self.bus.receive(self.name)
            if msg:
                self.handle(msg)
            time.sleep(0.1)

    def handle(self, msg):
        pass

    def stop(self):
        self.running = False

# ---------------------- Planner Agent ----------------------
class PlannerAgent(Agent):
    def handle(self, msg):
        if msg['type'] == 'goal':
            goal = msg['goal']
            print(f"[Planner] Goal received: {goal}")

            # Simple decomposition logic (can replace with LLM)
            steps = [
                f"Understand basics of {goal}",
                f"Practice core skills of {goal}",
                f"Build small project in {goal}",
                f"Review and optimize {goal}"
            ]

            for step in steps:
                self.bus.send('executor', {
                    'type': 'task',
                    'task': step
                })

# ---------------------- Executor Agent ----------------------
class ExecutorAgent(Agent):
    def handle(self, msg):
        if msg['type'] == 'task':
            task = msg['task']
            print(f"[Executor] Working on: {task}")

            # Simulated execution
            time.sleep(1)
            result = f"Done: {task}"

            self.memory.add(result)

            self.bus.send('reviewer', {
                'type': 'result',
                'result': result
            })

# ---------------------- Reviewer Agent ----------------------
class ReviewerAgent(Agent):
    def handle(self, msg):
        if msg['type'] == 'result':
            result = msg['result']
            print(f"[Reviewer] Evaluating: {result}")

            feedback = f"Good progress on: {result}"
            self.memory.add(feedback)

            self.bus.send('manager', {
                'type': 'feedback',
                'feedback': feedback
            })

# ---------------------- Manager Agent ----------------------
class ManagerAgent(Agent):
    def handle(self, msg):
        if msg['type'] == 'feedback':
            print(f"[Manager] Feedback received: {msg['feedback']}")

# ---------------------- System ----------------------
class LearningSystem:
    def __init__(self):
        self.bus = MessageBus()
        self.memory = Memory()

        self.agents = {
            'planner': PlannerAgent('planner', self.bus, self.memory),
            'executor': ExecutorAgent('executor', self.bus, self.memory),
            'reviewer': ReviewerAgent('reviewer', self.bus, self.memory),
            'manager': ManagerAgent('manager', self.bus, self.memory)
        }

    def start(self):
        for agent in self.agents.values():
            agent.start()

    def stop(self):
        for agent in self.agents.values():
            agent.stop()

    def set_goal(self, goal):
        self.bus.send('planner', {
            'type': 'goal',
            'goal': goal
        })

# ---------------------- Run ----------------------
if __name__ == '__main__':
    system = LearningSystem()
    system.start()

    # Example Goal
    system.set_goal("Learn Machine Learning")

    try:
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        system.stop()
