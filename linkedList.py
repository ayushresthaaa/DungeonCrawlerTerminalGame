class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

class LinkedList:
    """A simple singly linked list to store logs or actions."""
    def __init__(self):
        self.head = None

    def append(self, data):
        new_node = Node(data)
        if not self.head:
            self.head = new_node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = new_node

    def get_last_n(self, n):
        """Return the last n elements as a list."""
        result = []
        current = self.head
        while current:
            result.append(current.data)
            current = current.next
        return result[-n:]

    
    def __iter__(self):
        current = self.head
        while current:
            yield current.data
            current = current.next

    def pop_front(self):
        """Remove and return the first element, or None if empty."""
        if not self.head:
            return None
        data = self.head.data
        self.head = self.head.next
        return data