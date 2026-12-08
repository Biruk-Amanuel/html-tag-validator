class Node:
    def __init__(self, value, next = None):
        self.value = value
        self.next = next

class Stack:
    def __init__(self):
        self.top = None
        self.size = 0

    def is_empty(self):
        return self.top is None

    def push(self, value):
        node = Node(value)
        node.next = self.top
        self.top = node
        self.size += 1

    def pop(self):
        if self.is_empty():
            raise IndexError("Stack is empty!")
        top_val = self.top
        self.top = self.top.next
        self.size -= 1
        return top_val.value

    def peek(self):
        if self.is_empty():
            raise IndexError("Stack is empty!")
        return self.top.value
     