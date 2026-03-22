"""
Teaching with Analogies Module
Provides analogies and real-world examples for complex technical concepts
to enhance learning and understanding.
"""

import json
from typing import Dict, List, Tuple, Optional

# Comprehensive analogy database for common technical concepts
ANALOGIES_DATABASE = {
    # Digital Electronics
    "digital electronics": {
        "analogy": "Digital electronics is like a light switch system",
        "explanation": "Just as light switches are either ON or OFF (binary), digital electronics uses 1s and 0s to represent information",
        "example": "A light switch controlling a lamp is like a transistor controlling current flow - two states: conducting or not conducting"
    },
    "binary": {
        "analogy": "Binary is like a coin flip",
        "explanation": "A coin has two sides (heads/tails), binary has two states (0/1). Computers use binary to represent all information",
        "example": "Multiple coin flips can represent complex information: HHT = 110, THH = 011"
    },
    "gate": {
        "analogy": "Logic gates are like decision gates at a theme park",
        "explanation": "Just as gates control who enters based on rules, logic gates control signal flow based on input conditions",
        "example": "An AND gate is like a security gate that opens only when BOTH your ticket is valid AND your ID matches"
    },
    "transistor": {
        "analogy": "A transistor is like a water tap",
        "explanation": "Turning a tap controls water flow; applying voltage to a transistor controls electrical current flow",
        "example": "Fully open tap = transistor fully ON (maximum current), closed tap = transistor OFF (no current)"
    },
    "processor": {
        "analogy": "A CPU is like a brain processing thoughts",
        "explanation": "Just as your brain receives inputs, processes them, and produces outputs, a CPU receives instructions, executes them, and produces results",
        "example": "When you see 2+3, your brain calculates 5. Similarly, a CPU receives ADD instruction and produces the result"
    },
    "memory": {
        "analogy": "Computer memory is like a mailbox system",
        "explanation": "RAM is like a librarian's desk (fast access but limited), hard drive is like a library (slower but huge capacity)",
        "example": "Frequently used books kept on desk (RAM) vs archived books in storage (hard disk) - same concept"
    },
    
    # Data Structures
    "array": {
        "analogy": "An array is like a parking lot with numbered spaces",
        "explanation": "Each parking space has a specific location (index), and you can quickly find what's in any space",
        "example": "Array[5] is like going directly to parking space #5 - instant access regardless of array size"
    },
    "linked list": {
        "analogy": "A linked list is like a treasure hunt chain",
        "explanation": "Each clue points to the next location; you must follow links sequentially",
        "example": "Clue 1 → Clue 2 → Clue 3 → Treasure. You can't skip to Clue 3 directly; must follow the chain"
    },
    "stack": {
        "analogy": "A stack is like a stack of plates",
        "explanation": "You add and remove items from the top - Last In, First Out (LIFO)",
        "example": "In a restaurant, clean plates are stacked; you take from the top, not the bottom"
    },
    "queue": {
        "analogy": "A queue is like a line at a ticket counter",
        "explanation": "First person in line is served first - First In, First Out (FIFO)",
        "example": "People waiting in line: first person to join is first to get ticket"
    },
    "tree": {
        "analogy": "A tree data structure is like a family tree",
        "explanation": "Parent nodes have children; each child can have their own children (hierarchy)",
        "example": "You are a child of your parents, who are children of grandparents - hierarchical relationships"
    },
    "hash table": {
        "analogy": "A hash table is like a library catalog system",
        "explanation": "Instead of searching every book, use an index to find the shelf immediately",
        "example": "ISBN → automatically tells you the shelf; hash function converts key to storage location"
    },
    
    # Algorithms
    "recursion": {
        "analogy": "Recursion is like looking in a mirror that reflects another mirror",
        "explanation": "A function calls itself to solve smaller versions of the same problem",
        "example": "To find total apples in nested baskets: count this basket's apples + count apples in (basket inside)"
    },
    "sorting": {
        "analogy": "Sorting is like arranging books on a shelf by height",
        "explanation": "Comparing items and rearranging them in a specific order",
        "example": "Bubble sort is like children standing in line, comparing neighbors, and swapping if wrong order"
    },
    "binary search": {
        "analogy": "Binary search is like finding a word in a dictionary by splitting pages",
        "explanation": "Open dictionary in middle - if word is alphabetically after, search right half; else search left half",
        "example": "Looking for 'Zebra': open middle, see 'M', search right half, continue halving until found"
    },
    "graph": {
        "analogy": "A graph is like a network of cities connected by roads",
        "explanation": "Cities are nodes, roads are edges; shows relationships and connections",
        "example": "Social media friends: you are a node, friendships are edges connecting you to other nodes"
    },
    
    # Database Concepts
    "database": {
        "analogy": "A database is like a well-organized filing cabinet",
        "explanation": "Drawers are tables, folders are rows, documents are records organized systematically",
        "example": "Student database: table='Students', rows=individual students, columns=name, ID, GPA"
    },
    "index": {
        "analogy": "A database index is like a book's index page",
        "explanation": "Instead of reading every page, use index to jump directly to relevant pages",
        "example": "Index on 'email' column: quickly find student by email without scanning all records"
    },
    "join": {
        "analogy": "A database join is like matching two guest lists",
        "explanation": "Combining data from two tables based on common information",
        "example": "Combine 'Students' table (name, ID) with 'Grades' table (ID, score) using ID as the connector"
    },
    
    # OOP Concepts
    "class": {
        "analogy": "A class is like a blueprint for a house",
        "explanation": "The blueprint defines structure; each built house (object) follows that blueprint",
        "example": "Car class defines: wheels, engine, doors; each Car object (Toyota, Honda) has these properties"
    },
    "inheritance": {
        "analogy": "Inheritance is like genetic inheritance in families",
        "explanation": "Children inherit traits from parents; child classes inherit properties from parent classes",
        "example": "Vehicle is parent class with 'color' property; Car inherits 'color' from Vehicle"
    },
    "polymorphism": {
        "analogy": "Polymorphism is like different animals making sounds",
        "explanation": "Same action (makeSound) produces different results depending on the animal",
        "example": "Dog.makeSound() = 'Woof', Cat.makeSound() = 'Meow' - same method, different implementations"
    },
    "encapsulation": {
        "analogy": "Encapsulation is like a capsule containing medicine",
        "explanation": "Internal details are hidden; users interact only with public interface",
        "example": "Car engine complexity is hidden; you only interact with steering wheel, pedals, buttons"
    },
    
    # Network Concepts
    "tcp": {
        "analogy": "TCP is like sending a registered letter",
        "explanation": "Guaranteed delivery with acknowledgment; sender waits for confirmation",
        "example": "You send letter, recipient signs receipt, you know it arrived safely"
    },
    "udp": {
        "analogy": "UDP is like shouting in a crowded room",
        "explanation": "Broadcasts message without waiting for confirmation; fast but may lose data",
        "example": "You shout announcement; some people hear, some don't - but it's fast"
    },
    "ip address": {
        "analogy": "IP address is like your home address",
        "explanation": "Unique identifier that allows others to find and send information to you",
        "example": "123 Main Street identifies your house; 192.168.1.1 identifies your computer on network"
    },
    "firewall": {
        "analogy": "A firewall is like a security guard at building entrance",
        "explanation": "Allows legitimate traffic in/out, blocks suspicious activity",
        "example": "Security guard checks IDs (packets); authorizes employees (allowed ports), denies strangers"
    },
    
    # Machine Learning
    "machine learning": {
        "analogy": "Machine learning is like learning to ride a bicycle",
        "explanation": "You practice (train), fall sometimes (errors), adjust techniques, improve gradually",
        "example": "Algorithm practices on training data, measures errors, adjusts parameters, repeats until accurate"
    },
    "neural network": {
        "analogy": "Neural networks are like brain neurons communicating",
        "explanation": "Artificial neurons connected like brain cells; signals flow through network to make decisions",
        "example": "When you see cat: retina → nerve cells → brain processes → output 'cat'. Similarly, pixels → neurons → output"
    },
    "training": {
        "analogy": "Training a model is like teaching a student",
        "explanation": "Provide examples (data), check answers (loss), correct mistakes, practice repeatedly",
        "example": "Show algorithm many examples of cats/dogs, evaluate accuracy, adjust, repeat until expert"
    },
    
    # Security Concepts
    "encryption": {
        "analogy": "Encryption is like writing in secret code",
        "explanation": "Plain text transformed into unreadable ciphertext; only those with key can decode",
        "example": "Message 'HELLO' encrypted with Caesar cipher (shift 3) → 'KHOOR'. Without key, meaningless"
    },
    "authentication": {
        "analogy": "Authentication is like proving your identity with ID card",
        "explanation": "Verify you are who you claim; validates credentials before granting access",
        "example": "Password login: 'I am John' → verify password matches John's record → grant access"
    },
    "hash": {
        "analogy": "A hash function is like a fingerprint scanner",
        "explanation": "Converts large data to unique small value; same data always produces same hash",
        "example": "Password 'SecurePass123' always produces same hash; cannot reverse to get original password"
    }
}


def get_analogy(topic: str) -> Optional[Dict[str, str]]:
    """
    Retrieve an analogy for a given topic.
    
    Args:
        topic: The technical topic to get an analogy for
        
    Returns:
        Dictionary with 'analogy', 'explanation', 'example' keys, or None if not found
    """
    topic_lower = topic.lower().strip()
    
    # Direct match
    if topic_lower in ANALOGIES_DATABASE:
        return ANALOGIES_DATABASE[topic_lower]
    
    # Partial match (search in keys)
    for key, value in ANALOGIES_DATABASE.items():
        if topic_lower in key or key in topic_lower:
            return value
    
    return None


def enhance_explanation_with_analogy(explanation: str, topic: str = "") -> str:
    """
    Enhance an explanation by adding relevant analogies.
    
    Args:
        explanation: The original explanation
        topic: Topic to search for analogies (extracted from explanation if empty)
        
    Returns:
        Enhanced explanation with analogy included
    """
    if not topic:
        # Try to extract key concepts from explanation
        topic = explanation.split()[0] if explanation else ""
    
    analogy = get_analogy(topic)
    
    if not analogy:
        return explanation
    
    enhanced = f"""
{explanation}

✨ ANALOGY TO UNDERSTAND BETTER:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Think of it like this: {analogy['analogy']}

Explanation: {analogy['explanation']}

Real-world Example: {analogy['example']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    return enhanced


def extract_topics_from_text(text: str) -> List[str]:
    """
    Extract technical topics from text to find relevant analogies.
    
    Args:
        text: The text to analyze
        
    Returns:
        List of found topics
    """
    found_topics = []
    text_lower = text.lower()
    
    for topic in ANALOGIES_DATABASE.keys():
        if topic in text_lower:
            found_topics.append(topic)
    
    return found_topics


def create_learning_narrative(question: str, answer: str, topics: List[str] = None) -> str:
    """
    Create a comprehensive learning narrative by combining answer with analogies.
    
    Args:
        question: The user's question
        answer: The generated answer
        topics: List of topics to include analogies for
        
    Returns:
        Enhanced narrative with analogies
    """
    if topics is None:
        topics = extract_topics_from_text(answer)
    
    narrative = f"""
📚 LEARNING NARRATIVE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

❓ Question: {question}

📖 Detailed Explanation:
{answer}
"""
    
    if topics:
        narrative += "\n\n💡 REAL-WORLD ANALOGIES:\n"
        for topic in topics:
            analogy = get_analogy(topic)
            if analogy:
                narrative += f"""
┌─ {topic.upper()}
├─ Analogy: {analogy['analogy']}
├─ Why this works: {analogy['explanation']}
└─ Example: {analogy['example']}

"""
    
    return narrative


def generate_teaching_response(question: str, base_answer: str) -> str:
    """
    Generate a teaching response that combines the base answer with analogies.
    
    Args:
        question: User's question
        base_answer: The base answer/explanation
        
    Returns:
        Complete teaching response with analogies
    """
    topics = extract_topics_from_text(base_answer)
    
    response = f"""
📚 COMPREHENSIVE LEARNING RESPONSE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

❓ YOUR QUESTION:
{question}

📖 MAIN EXPLANATION:
{base_answer}
"""
    
    if topics:
        response += "\n\n🔗 CONNECTING TO REAL-WORLD:\n"
        response += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        
        for topic in set(topics):  # Remove duplicates
            analogy = get_analogy(topic)
            if analogy:
                response += f"""
📌 Understanding "{topic.title()}":
   • Analogy: {analogy['analogy']}
   • Explanation: {analogy['explanation']}
   • Real Example: {analogy['example']}
"""
    
    response += "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    return response


# Test function
if __name__ == "__main__":
    # Test basic analogy retrieval
    print("=== Testing Analogy Module ===\n")
    
    test_topics = ["binary", "recursion", "database", "neural network"]
    
    for topic in test_topics:
        analogy = get_analogy(topic)
        if analogy:
            print(f"Topic: {topic.upper()}")
            print(f"Analogy: {analogy['analogy']}")
            print(f"Explanation: {analogy['explanation']}")
            print(f"Example: {analogy['example']}\n")
    
    # Test teaching response generation
    print("\n=== Testing Teaching Response ===\n")
    sample_question = "What is a binary search?"
    sample_answer = "Binary search is an efficient algorithm that works on sorted data by repeatedly dividing the search space in half. It reduces search time from O(n) to O(log n)."
    
    response = generate_teaching_response(sample_question, sample_answer)
    print(response)
