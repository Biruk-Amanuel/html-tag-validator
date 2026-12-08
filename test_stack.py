import unittest
from stack import (Node, 
                   Stack)
class TestStackImplementation(unittest.TestCase):
    def test_empty_stack_behaviour(self):
        stk = Stack()
        self.assertIsNone(stk.top)
        self.assertEqual(stk.size, 0)
        self.assertEqual(stk.is_empty(), True)
        with self.assertRaises(IndexError):
            stk.pop()
        with self.assertRaises(IndexError):
            stk.peek()
    
    def test_push_and_pop_operations(self):
        stk = Stack()
        stk.push(10)
        self.assertEqual(stk.top.value, 10)
        self.assertEqual(stk.size, 1)
        self.assertEqual(stk.is_empty(), False)
        self.assertEqual(stk.peek(), 10)
        stk.push(20)
        self.assertEqual(stk.top.value, 20)
        self.assertEqual(stk.size, 2)
        self.assertEqual(stk.peek(), 20)
        popped_value = stk.pop()
        self.assertEqual(popped_value, 20)
        self.assertEqual(stk.size, 1)
        self.assertEqual(stk.top.value, 10)
        self.assertEqual(stk.peek(), 10)
        stk.pop()
        self.assertEqual(stk.size, 0)
        self.assertEqual(stk.is_empty(), True)
        self.assertIsNone(stk.top)
        with self.assertRaises(IndexError):
            stk.pop()
        with self.assertRaises(IndexError):
            stk.peek()
if __name__ == "__main__":
    unittest.main()
